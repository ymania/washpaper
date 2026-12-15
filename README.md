# Paper Preflight · 论文交稿前自查

将本仓库克隆到名为 paper-preflight 的目录，复制该目录 到 ~/.codex/skills/，新会话附上 docx。运行环境 Python 3.10+，安装 python -m pip install python-docx。

> 用 $paper-preflight 自查这篇论文，只清理普通正文里的白灰底纹和误插的汉字间空格，保留英文和单位间隔。列出手动换行供我确认，另给逐段修改报告和润色建议，原稿不动。

## 本地命令（在技能目录运行）
    python scripts/check.py demo.docx scan
    python scripts/check.py demo.docx result --clean 1,3 --split 2

第二行仅为段号示例，请读 scan/audit.txt 再选。每次指定不存在的新目录。clean 清除直接设置的纯浅灰或白底及同一文本节点内汉字之间的半角空格；split 将指定简单单运行段落的全部手动换行转成段落。复杂段落可能跳过。fixed.docx 为副本，audit.txt 含原文，勿公开。polish.md 由调用技能的 AI 单独撰写，不由脚本生成。

不操作 WPS 界面。表格、页眉页脚、修订、跨文本节点空格、继承底纹及版式请人工复核。不要用于数字签名文件。回退直接使用原稿。
