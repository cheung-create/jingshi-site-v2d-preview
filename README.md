# 劲实官网多语言生成工具（17 种语言，2026-12-14）

- base_site/：三语版（英、印尼、菲律宾）原始网站，是生成的底稿。改英文、印尼语、菲律宾语内容改这里。
- translations/<语言>_1..5.json：14 种语言的译文，编号对应 source.json 里的英文。改译文改这里。
- 生成：`python build.py`，结果在 site_out/（需要 beautifulsoup4）。检查：`python check.py`、`python validate.py ja`。
- base_site 里的基准网址是占位的 https://touchigh.github.io/jingshi/；发布到预览网站时整体替换成正式网址，404.html 用仓库里的那份。
- check.py 里的 “codes” 一项有误报（中日文紧挨型号、换行拼接），需人工看。
- 改了英文文字后：运行 extract.py 会重新编号 source.json，已有译文编号会对不上，先备份并按英文原句迁移。
