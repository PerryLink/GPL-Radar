from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from .models import ScanResult


def report_result(result: ScanResult):
    console = Console()

    if result.similarity >= 0.8:
        # 红色高危警报
        title = Text("⚠️  GPL CONTAMINATION DETECTED", style="bold red")
        content = f"""
[bold]相似度:[/bold] {result.similarity * 100:.1f}%
[bold]匹配的 Hash 数量:[/bold] {result.matched_hashes}/{result.total_hashes}
[bold]文件:[/bold] {result.file_path}
"""

        if result.matches:
            content += "\n[bold]匹配的代码段:[/bold]\n"
            for match in result.matches[:5]:  # 只显示前 5 个匹配
                content += f"  - 行 {match.start_line}-{match.end_line}"
                if match.source_info:
                    content += f" (疑似来源: {match.source_info.file})"
                content += "\n"

        panel = Panel(content, title=title, border_style="red", expand=False)
        console.print(panel)
    elif result.similarity >= 0.5:
        # 黄色警告
        console.print(f"[yellow]⚠️  检测到中等相似度: {result.similarity * 100:.1f}%[/yellow]")
    else:
        # 绿色安全
        console.print(f"[green]✓ 未检测到 GPL 污染 (相似度: {result.similarity * 100:.1f}%)[/green]")
