"""Turn the docs HTML into clean Markdown for AI tools (used by build.py).

Only the Python standard library is used. The rules follow the markup of
src/index.html: tabs per platform, framework switches, code blocks with a
header, endpoints, callouts, steps and tables.
"""
import html
import re
from html.parser import HTMLParser

VOID = {"br", "img", "input", "meta", "link", "hr", "source", "wbr"}
PLATFORM_NAMES = {
    "react": "React", "javascript": "JavaScript", "react-native": "React Native", "python": "Python",
    "swift": "Swift", "kotlin": "Kotlin", "flutter": "Flutter", "go": "Go", "java": "Java",
    "ruby": "Ruby", "rest": "REST API",
}
FRAMEWORK_NAMES = {"django": "Django", "fastapi": "FastAPI"}
# "Copy for AI" lets the reader pick a stack; these marks say which stack a block is for.
# They are HTML comments, so the Markdown still reads normally with them in.
ONLY_OPEN = "<!--wb:only {}-->"
ONLY_CLOSE = "<!--/wb:only-->"
ONLY_RE = __import__("re").compile(r"^[ \t]*<!--/?wb:only[^>]*-->[ \t]*\n(?:[ \t]*\n)?", __import__("re").M)

TAB_STACK = {"react": "react", "javascript": "javascript node", "flutter": "flutter", "python": "python", "rest": "rest"}
PICK_STACK = {
    "node": "node", "express": "node", "python": "python", "django": "python", "fastapi": "python",
    "flask": "python", "other": "rest", "rest": "rest", "react": "react", "flutter": "flutter", "web": "javascript",
}


def label_stack(label: str) -> str:
    """Which stack a code block's label names; "" when it names none (a file name, "Response 200")."""
    low = label.lower()
    if low.startswith("flutter"):
        return "flutter"
    if low.startswith("python"):
        return "python"
    if low.startswith("rest (inside the user"):  # also what a native app without a package uses
        return "rest apprest"
    if low.startswith("rest (") or low == "rest":
        return "rest"
    if low.startswith("javascript / node.js") or low.startswith("node.js"):
        return "node"
    if low.startswith("javascript or react"):
        return "javascript react"
    if low.startswith("vue / angular"):
        return "javascript"
    if low.startswith("javascript, the user"):
        return "javascript"
    if low.startswith("javascript"):  # plain "JavaScript": the same client in an app and on a server
        return "javascript node"
    if low.startswith("react native"):
        return ""
    if low.startswith("react"):
        return "react"
    return ""


def code_stack(code: str) -> str:
    """Which stack a code sample is for, from what it imports. Used only outside tabs and pickers."""
    if "package:wibechat_flutter" in code or "wibechat_flutter:" in code:
        return "flutter"
    if "@wibechat/react" in code or "<WibeChatProvider" in code:
        return "react"
    if "from wibechat import" in code or "pip install" in code and "wibechat" in code:
        return "python"
    if "@wibechat/core" in code:
        return "javascript node"
    return ""


LEAD_STACK = {
    "react": "react", "any javascript app": "javascript", "javascript": "javascript node", "flutter": "flutter",
    "python": "python", "node.js": "node", "rest": "rest", "rest api": "rest",
}


def only(stack: str, blocks: list) -> list:
    return [ONLY_OPEN.format(stack)] + blocks + [ONLY_CLOSE] if stack and blocks else blocks


def strip_stack_marks(markdown: str) -> str:
    return ONLY_RE.sub("", markdown)


SKIP_CLASSES = {"breadcrumbs", "page-nav", "platform-tabs", "platform-tabs-wrapper", "fw-switch", "endpoint-chevron", "copy-btn"}
LANG_BY_EXT = {
    "py": "python", "js": "javascript", "jsx": "jsx", "ts": "typescript", "tsx": "tsx", "dart": "dart",
    "json": "json", "yaml": "yaml", "yml": "yaml", "xml": "xml", "plist": "xml", "env": "bash", "sh": "bash",
    "html": "html", "css": "css", "kt": "kotlin", "swift": "swift", "go": "go", "rb": "ruby", "java": "java",
}


class Node:
    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    @property
    def classes(self):
        return set((self.attrs.get("class") or "").split())

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)

    def find_all(self, pred):
        for c in self.children:
            if isinstance(c, Node):
                if pred(c):
                    yield c
                yield from c.find_all(pred)


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def code_language(label: str) -> str:
    label = label.strip()
    low = label.lower()
    if low in LANG_BY_EXT.values() or low in ("bash", "shell", "text", "prompt", "curl"):
        return {"curl": "bash", "prompt": "text"}.get(low, low)
    ext = low.rsplit(".", 1)[-1] if "." in low else ""
    if low.startswith(".env"):
        return "bash"
    return LANG_BY_EXT.get(ext, "")


class Renderer:
    def __init__(self, link):
        self.link = link  # turns an href into an absolute URL
        self.in_stack = 0  # above 0 while inside a part already marked for one stack

    # ---- inline ----------------------------------------------------------
    def inline(self, node) -> str:
        out = []
        for c in node.children:
            if isinstance(c, str):
                out.append(re.sub(r"\s+", " ", c))
                continue
            if c.tag in ("svg", "button", "script", "style", "input", "select", "textarea") or c.classes & SKIP_CLASSES:
                continue
            inner = self.inline(c)
            if c.tag == "code":
                t = c.text()
                out.append(f"`{t}`" if "`" not in t else f"`` {t} ``")
            elif c.tag in ("strong", "b"):
                out.append(f"**{inner.strip()}**" if inner.strip() else "")
            elif c.tag in ("em", "i"):
                out.append(f"*{inner.strip()}*" if inner.strip() else "")
            elif c.tag == "a":
                href = c.attrs.get("href", "")
                target = self.link(href) if href else ""
                out.append(f"[{inner.strip()}]({target})" if target and inner.strip() else inner)
            elif c.tag == "br":
                out.append("  \n")
            else:
                out.append(inner)
        return "".join(out)

    # ---- blocks ----------------------------------------------------------
    def blocks(self, node, depth=0) -> list[str]:
        parts: list[str] = []
        inline_run: list = []
        run = ""                  # the stack of the platform-led run we are in, if any
        entered = self.in_stack   # in_stack is raised for a run; restored on the way out

        def flush():
            if inline_run:
                text = self.inline(Node("p", [])) if False else self.inline_nodes(inline_run).strip()
                if text:
                    parts.append(text)
                inline_run.clear()

        for c in node.children:
            if isinstance(c, str) or c.tag in ("a", "code", "strong", "b", "em", "i", "span", "br") and not (c.classes & {"callout-title"}):
                if isinstance(c, Node) and c.classes & SKIP_CLASSES:
                    continue
                inline_run.append(c)
                continue
            flush()
            # Outside tabs, "<p><strong>Flutter</strong> (...)</p>" starts the part for that
            # platform; it runs to the next such paragraph, the next heading or the end.
            lead = "" if entered else self.lead_stack(c)
            if run and (lead or c.tag in ("h2", "h3", "h4", "h5")):
                parts.append(ONLY_CLOSE)
                run = ""
                self.in_stack = entered
            if lead:
                parts.append(ONLY_OPEN.format(lead))
                run = lead
                self.in_stack = entered + 1
                parts.extend(self.block(c, depth))
                continue
            parts.extend(self.block(c, depth))
        flush()
        if run:
            parts.append(ONLY_CLOSE)
        self.in_stack = entered
        return [p for p in parts if p and p.strip()]

    def lead_stack(self, c) -> str:
        if c.tag != "p" or not c.children:
            return ""
        first = c.children[0]
        if isinstance(first, str) or first.tag not in ("strong", "b"):
            return ""
        return LEAD_STACK.get(first.text().strip().lower(), "")

    def inline_nodes(self, nodes) -> str:
        holder = Node("span", [])
        holder.children = nodes
        return self.inline(holder)

    def block(self, c, depth) -> list[str]:
        cls = c.classes
        if c.tag in ("svg", "button", "script", "style", "form", "input", "select", "textarea", "label") or cls & SKIP_CLASSES:
            return []
        if "coming-soon" in cls:
            return []
        if c.tag == "h2":
            return [f"# {self.inline(c).strip()}"]
        if c.tag == "h3":
            return [f"## {self.inline(c).strip()}"]
        if c.tag == "h4":
            return [f"### {self.inline(c).strip()}"]
        if c.tag == "h5":
            return [f"#### {self.inline(c).strip()}"]
        if c.tag == "p":
            t = self.inline(c).strip()
            return [t] if t else []
        if c.tag == "pre":
            return [self.fence("", c.text())]
        if "code-block" in cls:
            label_node = next(c.find_all(lambda n: "code-lang" in n.classes), None)
            pre = next(c.find_all(lambda n: n.tag == "pre"), None)
            if pre is None:
                return []
            label = label_node.text().strip() if label_node else ""
            lang = code_language(label)
            caption = f"`{label}`:" if label and not lang or (label and ("." in label or "/" in label)) else ""
            if label and not lang and " " in label:  # "Example Request", "Example Response"
                caption = f"*{label}*:"
            code = pre.text()
            if not lang:
                start = code.lstrip()[:1]
                lang = "bash" if code.lstrip().startswith("curl") else "json" if start in "{[" and start else ""
            stack = label_stack(label) or ("" if self.in_stack else code_stack(code))
            return only(stack, [x for x in (caption, self.fence(lang, code)) if x])
        if "tab-content" in cls and c.attrs.get("data-platform"):
            if next(c.find_all(lambda n: "coming-soon" in n.classes), None) and not next(c.find_all(lambda n: "code-block" in n.classes), None):
                return []
            self.in_stack += 1
            body = self.blocks(c, depth + 1)
            self.in_stack -= 1
            name = PLATFORM_NAMES.get(c.attrs["data-platform"], c.attrs["data-platform"])
            return only(TAB_STACK.get(c.attrs["data-platform"], ""), [f"**{name}**"] + body) if body else []
        if "pick-content" in cls and c.attrs.get("data-pick"):
            self.in_stack += 1
            body = self.blocks(c, depth + 1)
            self.in_stack -= 1
            return only(PICK_STACK.get(c.attrs["data-pick"], ""), body)
        if "fw-content" in cls and c.attrs.get("data-framework"):
            body = self.blocks(c, depth + 1)
            name = FRAMEWORK_NAMES.get(c.attrs["data-framework"], c.attrs["data-framework"])
            return [f"**Framework: {name}**"] + body if body else []
        if "endpoint" in cls and c.tag == "div":
            method = next(c.find_all(lambda n: "endpoint-method" in n.classes), None)
            path = next(c.find_all(lambda n: "endpoint-path" in n.classes), None)
            desc = next(c.find_all(lambda n: "endpoint-desc" in n.classes), None)
            body = next(c.find_all(lambda n: "endpoint-body" in n.classes), None)
            head = f"### {method.text().strip() if method else ''} `{path.text().strip() if path else ''}`"
            if desc and desc.text().strip():
                head += f" — {desc.text().strip()}"
            return [head] + (self.blocks(body, depth + 1) if body else [])
        if "callout" in cls:
            title = next(c.find_all(lambda n: "callout-title" in n.classes), None)
            body = next(c.find_all(lambda n: "callout-body" in n.classes), c)
            inner = []
            for x in body.children:
                if isinstance(x, Node) and "callout-title" in x.classes:
                    continue
                inner.extend(self.block(x, depth) if isinstance(x, Node) else ([x.strip()] if x.strip() else []))
            text = "\n\n".join(inner)
            lead = f"**{title.text().strip()}:** " if title else ""
            return ["\n".join("> " + line if line else ">" for line in (lead + text).split("\n"))]
        if c.tag in ("ul", "ol"):
            lines = []
            for n, li in enumerate((x for x in c.children if isinstance(x, Node) and x.tag == "li"), 1):
                sub = self.blocks(li, depth + 1)
                first, rest = (sub[0], sub[1:]) if sub else ("", [])
                bullet = f"{n}." if c.tag == "ol" else "-"
                lines.append(f"{bullet} {first}")
                for r in rest:
                    lines.append("\n".join("   " + line for line in r.split("\n")))
            return ["\n".join(lines)]
        if c.tag == "table":
            rows = list(c.find_all(lambda n: n.tag == "tr"))
            if not rows:
                return []
            grid = [[self.inline(cell).strip().replace("|", "\\|").replace("\n", " ") for cell in r.children
                     if isinstance(cell, Node) and cell.tag in ("th", "td")] for r in rows]
            width = max(len(r) for r in grid)
            grid = [r + [""] * (width - len(r)) for r in grid]
            out = ["| " + " | ".join(grid[0]) + " |", "|" + "---|" * width]
            out += ["| " + " | ".join(r) + " |" for r in grid[1:]]
            return ["\n".join(out)]
        if "step" in cls:
            return self.blocks(c, depth + 1)
        return self.blocks(c, depth + 1)

    @staticmethod
    def fence(lang: str, code: str) -> str:
        code = code.strip("\n")
        ticks = "````" if "```" in code else "```"
        return f"{ticks}{lang}\n{code}\n{ticks}"


def section_markdown(section_html: str, link) -> str:
    builder = TreeBuilder()
    builder.feed(section_html)
    md = "\n\n".join(Renderer(link).blocks(builder.root))
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"
