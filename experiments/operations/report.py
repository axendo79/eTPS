"""Local Markdown export. JSON retains exact fractions, provenance and reasons."""
from fractions import Fraction as F
from html import escape


def table(columns, rows):
    def line(cells):
        def cell(x):
            if x is None:
                return "NA"
            if type(x) is bool:
                return "yes" if x else "no"
            return escape(str(x)).replace("\r", " ").replace("|", "\\|").replace("\n", " ")
        return "| " + " | ".join(map(cell, cells)) + " |"
    return "\n".join([line(columns), line(["---"] * len(columns)), *map(line, rows)])


def ms(metric):
    return None if metric["value"] is None else F(metric["value"], 10**6)


def resource_line(values):
    return table(["Scope", "CPU ns", "GPU busy ns", "Peak RSS bytes", "Energy µJ"], [[
        values.get("scope", {}).get("value"), *(values[k]["value"] for k in
        ("cpu_ns", "gpu_busy_ns", "peak_rss_bytes", "energy_uj"))]])


def task_tables(domains):
    for clock, group in domains.items():
        yield f"## {escape(clock.title()).replace(chr(10), " ").replace(chr(13), " ")}"
        rows = group["tasks"]
        yield table(["Planned", "Submitted", "Valid", "Window", "Occupied", "Verified", "Tasks/s"],
                    [[group["planned"], group["submitted"], len(rows), ms(group["window_ns"]),
                      ms(group["occupied_ns"]), group["verified"]["value"], group["goodput"]["value"]]])
        if group["issues"]:
            yield table(["Excluded from complete rate", "Reason"], group["issues"].items())
        yield table(["Task", "Agent", "Sessions", "Terminal", "Correct", "Review", "On time",
                     "Units", "Mode", "Latency", "Output tokens/s"],
                    ([r["task"], r["agent"], len(r["sessions"]), r["V"]["terminal"]["value"],
                      r["correct"]["value"], r["review_passed"]["value"], r["within_budget"]["value"],
                      r["units"]["value"], r["mode"]["value"], ms(r["V"]["elapsed_ns"]),
                      r["generation_tps"]["value"]] for r in rows))
        yield table(["Task", "Approval wait", "Logged human", "Help conflict", "Corrections",
                     "Retries", "Rework", "Review", "Prompt tokens", "Compactions", "Retrieval"],
                    ([r["task"], ms(v["approval_wait_ns"]), ms(v["human_ns"]),
                      r["assistance_conflict"]["value"], v["correction_count"]["value"],
                      v["retry_count"]["value"], ms(v["rework_ns"]), ms(r["review_ns"]),
                      v["context_tokens"]["value"], v["compaction_count"]["value"], ms(v["retrieval_ns"])]
                     for r in rows for v in [r["V"]]))
        yield resource_line(group["resources"])
        forecasts = [(r["task"], r["C"]["value"]) for r in rows if r["C"]["value"] is not None]
        if forecasts:
            yield table(["Task", "Opportunities", "Coverage", "Risk", "Excess hits", "Brier", "ECE"],
                        ([name, c["opportunities"], c["coverage"], c["risk"], c["excess"], c["brier"],
                          c["ece"]] for name, c in forecasts))


def controller_markdown(domains):
    """Render any Controller.report() snapshot, including partial plans."""
    header = ("# Operational measurements\n\nTimes in ms unless marked. NA denotes unavailable "
              "or inapplicable evidence. Windows are separate. Occupancy includes valid rows only.")
    return "\n\n".join([header, *task_tables(domains)]) + "\n"


def groups(data):
    yield "# Operational measurements"
    yield ("Synthetic task schedules and mocked providers. Times in ms unless marked. "
           "NA means unavailable or inapplicable. JSON retains per-field sources and reasons. "
           "Each window stands alone. No cross-clock total or system ranking.")
    yield from task_tables(data["domains"])
    yield "## Provider clocks"
    yield table(["Route", "Clock", "Input tokens", "Output tokens", "Provider decode tokens/s"],
                ([name, p["clock"], p["input_tokens"]["value"], p["output_tokens"]["value"],
                  p["decode_tps"]["value"]] for name, p in data["providers"].items()))
    yield "## Memory configurations"
    yield ("Each configuration has its own 6,000 ms window and one 4,000 ms deadline. "
           "Prompt tokens include returned context. Write and retrieval times are stipulated.")
    yield table(["Configuration", "First hit", "Corrections", "Final hit", "Records returned",
                 "Store writes", "Write ms", "Lookup ms", "Prompt tokens", "Elapsed", "Verified"],
                ([name, m["first_hit"]["value"], v["correction_count"]["value"], m["final_hit"]["value"],
                  m["recalled_records"]["value"], m["store_writes"]["value"], m["store_write_ms"]["value"],
                  ms(v["retrieval_ns"]), v["context_tokens"]["value"], ms(v["elapsed_ns"]),
                  g["verified"]["value"]] for name, g in data["memory"].items()
                 for m, v in [(g["memory"], g["tasks"][0]["V"])]))
    if "host_simulation_only" in data:
        yield "## Local Python simulator only"
        yield resource_line(data["host_simulation_only"])
    yield ("Provider clocks exclude client waiting. Occupancy is a union. Goodput includes idle and "
           "failed time within a declared window. Logged human time omits unobserved assistance. "
           "No real model usage, mechanical strength, user effort or energy savings are established.")


def markdown(data):
    return "\n\n".join(groups(data)) + "\n"
