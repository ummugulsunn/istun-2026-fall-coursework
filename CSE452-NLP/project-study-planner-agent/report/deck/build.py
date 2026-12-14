import re
css=open("project/deck.css").read()
s="".join(re.sub(r"<aside>.*?</aside>","",open(f"project/slides/{i}.html").read(),flags=re.S) for i in("cover","how","results"))
open("preview.html","w").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Study Planner Agent</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400..800&family=JetBrains+Mono:wght@400..700&display=swap"><style>@page{{size:1920px 1080px;margin:0}}*{{margin:0;-webkit-print-color-adjust:exact}}body{{width:1920px}}section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden;break-after:page}}section:last-child{{break-after:auto}}table{{border-collapse:collapse}}td,th{{padding:.35em .6em;border-bottom:2px solid #C9CCC8}}
{css}</style></head><body>{s}</body></html>''')
