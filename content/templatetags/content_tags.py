from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def article_body(text: str):
    """빈 줄로 문단, '## '로 소제목을 만든다. 나머지는 모두 이스케이프한다."""
    out = []
    for block in (text or "").replace("\r\n", "\n").split("\n\n"):
        block = block.strip()
        if not block:
            continue
        lines = block.split("\n")
        para = []
        for line in lines:
            if line.startswith("## "):
                if para:
                    out.append("<p>" + "<br>".join(para) + "</p>")
                    para = []
                out.append("<h2>" + escape(line[3:].strip()) + "</h2>")
            else:
                para.append(escape(line))
        if para:
            out.append("<p>" + "<br>".join(para) + "</p>")
    return mark_safe("\n".join(out))


@register.filter
def stars(n):
    n = int(n or 0)
    return "★" * n + "☆" * (5 - n)
