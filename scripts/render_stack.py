"""Render the static technology panel using bundled Devicon logos."""
from pathlib import Path
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ASSETS = Path(__file__).resolve().parents[1] / "assets"


def add(parent, tag, **attrs):
    return ET.SubElement(parent, f"{{{NS}}}{tag}", {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def text(parent, x, y, value, size=13, color="#9bb2c5", weight="normal"):
    add(parent, "text", x=x, y=y, font_size=size, fill=color, font_weight=weight).text = value


def main():
    root = ET.Element(f"{{{NS}}}svg", {"viewBox": "0 0 500 350", "role": "img", "font-family": "Arial, sans-serif"})
    add(root, "rect", x=1, y=1, width=498, height=348, rx=10, fill="#091725", stroke="#29445a")
    text(root, 20, 24, "TOOLING", 10, "#53d6c3", "bold")
    text(root, 20, 49, "Technology stack", 21, "#e6edf3", "bold")
    text(root, 20, 69, "Languages and infrastructure tools")
    add(root, "path", d="M20 83H480 M20 192H480", stroke="#29445a")
    for i, (name, icon) in enumerate([
        ("Python", "python"), ("C", "c"), ("Bash", "bash"),
        ("Linux", "linux"), ("Docker", "docker"), ("Kubernetes", "kubernetes"),
    ]):
        x, y = 20 + (i % 3)*153, 100 + (i // 3)*43
        if icon == "bash":
            add(root, "rect", x=x, y=y, width=28, height=28, rx=5, fill="#b9cad8")
        logo = ET.parse(ASSETS / "icons" / f"{icon}.svg").getroot()
        logo.attrib.update({"x": str(x), "y": str(y), "width": "28", "height": "28"})
        root.append(logo)
        text(root, x+35, y+19, name, 14, "#e6edf3", "bold")
    text(root, 20, 215, "NETWORKING & CLOUD", 10, "#53d6c3", "bold")
    text(root, 20, 240, "FRRouting  ·  Open vSwitch  ·  VXLAN", 15, "#e6edf3")
    text(root, 20, 265, "QEMU/KVM  ·  OpenStack-style  ·  Containerlab", 15, "#e6edf3")
    add(root, "path", d="M20 280H480", stroke="#29445a")
    text(root, 20, 302, "RESEARCH TOOLS", 10, "#53d6c3", "bold")
    text(root, 20, 326, "eBPF / XDP  ·  AI agents  ·  MCP", 15, "#e6edf3")
    (ASSETS / "technology-stack.svg").write_text(ET.tostring(root, encoding="unicode") + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
