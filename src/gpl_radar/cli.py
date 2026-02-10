import typer
from pathlib import Path
from .analyzer import tokenize_code, compute_rolling_hash
from .database import FingerprintDatabase
from .reporter import report_result
from .models import ScanResult, Match

app = typer.Typer()


@app.command()
def scan(
    file_path: str = typer.Argument(..., help="要扫描的文件路径"),
    threshold: float = typer.Option(0.8, help="相似度阈值"),
    k: int = typer.Option(10, help="K-Gram 窗口大小"),
):
    """扫描文件中的 GPL 协议污染"""

    # 读取文件
    path = Path(file_path)
    if not path.exists():
        typer.echo(f"错误: 文件不存在 {file_path}", err=True)
        raise typer.Exit(1)

    code = path.read_text(encoding='utf-8', errors='ignore')

    # 检测语言
    ext_to_lang = {
        '.py': 'python',
        '.c': 'c',
        '.cpp': 'cpp',
        '.js': 'javascript',
        '.java': 'java',
        '.go': 'go',
    }
    language = ext_to_lang.get(path.suffix)

    # 加载指纹库
    db_path = Path(__file__).parent.parent.parent / "data" / "linux_kernel_hashes.pkl"
    meta_path = Path(__file__).parent.parent.parent / "data" / "metadata.json"

    db = FingerprintDatabase(str(db_path), str(meta_path))

    # 分析代码
    tokens = tokenize_code(code, language)
    hashes = compute_rolling_hash(tokens, k)

    # 比对指纹
    matches = []
    matched_count = 0
    for hash_value, start_idx, end_idx in hashes:
        if db.contains(hash_value):
            matched_count += 1
            source_info = db.get_source_info(hash_value)
            matches.append(Match(
                hash_value=hash_value,
                start_line=start_idx,
                end_line=end_idx,
                source_info=source_info
            ))

    # 计算相似度
    similarity = matched_count / len(hashes) if hashes else 0.0

    result = ScanResult(
        file_path=file_path,
        total_hashes=len(hashes),
        matched_hashes=matched_count,
        similarity=similarity,
        matches=matches
    )

    # 输出结果
    report_result(result)


if __name__ == "__main__":
    app()
