"""Render the profile dashboard from GitHub's contribution calendar."""
import argparse
import json
import os
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar {
      weeks { contributionDays { date contributionCount } }
    } }
  }
}"""
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)


def fetch_calendar():
    payload = json.dumps({"query": QUERY, "variables": {"login": "atoummomen"}}).encode()
    request = Request("https://api.github.com/graphql", data=payload, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Content-Type": "application/json",
        "User-Agent": "profile-dashboard",
    })
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub did not return the requested contribution calendar")
    return result


def element(parent, tag, **attrs):
    return ET.SubElement(parent, f"{{{NS}}}{tag}", {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, y, value, size=12, color="#9bb2c5", weight="normal"):
    node = element(parent, "text", x=x, y=y, font_size=size, fill=color, font_weight=weight)
    node.text = value
    return node


def render(data):
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    if not weeks:
        raise ValueError("Empty contribution calendar")
    root = ET.Element(f"{{{NS}}}svg", {"viewBox": "0 0 500 350", "role": "img", "font-family": "Arial, sans-serif"})
    element(root, "rect", x=1, y=1, width=498, height=348, rx=10, fill="#091725", stroke="#29445a")
    label(root, 20, 24, "GITHUB ACTIVITY", 10, "#53d6c3", "bold")
    label(root, 20, 49, "Engineering dashboard", 21, "#e6edf3", "bold")
    label(root, 20, 69, "Contribution activity", 13)
    element(root, "path", d="M20 83H480", stroke="#29445a")
    step = 8.5
    colors = ["#142b38", "#19564f", "#238475", "#35b39e", "#53d6c3"]
    counts = Counter()
    last_month = None
    last_label_x = -100
    for i, week in enumerate(weeks):
        days = week["contributionDays"]
        for day in days:
            when = date.fromisoformat(day["date"])
            count = day["contributionCount"]
            sunday = when - timedelta(days=(when.weekday() + 1) % 7)
            counts[sunday] += count
            row = (when.weekday() + 1) % 7
            level = 0 if count == 0 else 1 if count <= 2 else 2 if count <= 5 else 3 if count <= 9 else 4
            element(root, "rect", x=20+i*step, y=106+row*9, width=7, height=7, rx=1.4, fill=colors[level])
        if days:
            first = date.fromisoformat(days[0]["date"])
            if first.month != last_month:
                x = 20+i*step
                if i < len(weeks)-3 and x-last_label_x >= 29:
                    label(root, x, 100, first.strftime("%b"), 9)
                    last_label_x = x
                last_month = first.month
    label(root, 20, 183, "Less", 10)
    for i, color in enumerate(colors):
        element(root, "rect", x=49+i*11, y=175, width=8, height=8, rx=1.5, fill=color)
    label(root, 108, 183, "More", 10)
    element(root, "path", d="M20 197H480", stroke="#29445a")
    label(root, 20, 219, "Weekly contributions", 13)
    values = [counts[k] for k in sorted(counts)]
    maximum = max(values) or 1
    for y in (239, 272, 305):
        element(root, "path", d=f"M20 {y}H480", stroke="#20384a")
    points = [(20+i*460/max(1, len(values)-1), 305-v*66/maximum) for i, v in enumerate(values)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    element(root, "path", d=line+" L480 305 L20 305 Z", fill="#153e43")
    element(root, "path", d=line, stroke="#53d6c3", stroke_width=2, fill="none", stroke_linejoin="round")
    label(root, 20, 327, "Past year · UTC", 11)
    return ET.tostring(root, encoding="unicode")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input.read_text()) if args.input else fetch_calendar()
    svg = render(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
