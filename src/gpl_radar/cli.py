import typer
from pathlib import Path
from .analyzer import tokenize_code_with_lines, compute_rolling_hash
from .database import FingerprintDatabase, FingerprintDatabaseError
from .reporter import report_result
from .sarif import format_json, format_sarif
from .models import ScanResult, Match

app = typer.Typer()

# 随包发布的数据目录
DATA_DIR = Path(__file__).resolve().parent / "data"


@app.command()
def scan(
    file_path: str = typer.Argument(..., help="要扫描的文件路径"),
    threshold: float = typer.Option(
        0.8, min=0.0, max=1.0, help="相似度阈值（达到该值即判定为 GPL 污染）"
    ),
    k: int = typer.Option(10, min=1, help="K-Gram 窗口大小"),
    output_format: str = typer.Option(
        "text", "--format", help="输出格式: text, json, sarif"
    ),
    fail_on_match: bool = typer.Option(
        False,
        "--fail-on-match",
        help="达到污染阈值时返回退出码 1（适用于 CI / pre-commit 门禁）",
    ),
):
    """扫描文件中的 GPL 协议污染"""
    if output_format not in {"text", "json", "sarif"}:
        typer.echo(f"错误: 不支持的输出格式 {output_format}（可选: text, json, sarif）", err=True)
        raise typer.Exit(code=2)

    # 读取文件
    path = Path(file_path)
    if not path.exists():
        typer.echo(f"错误: 文件不存在 {file_path}", err=True)
        raise typer.Exit(code=2)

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
    db_path = DATA_DIR / "linux_kernel_hashes.pkl"
    meta_path = DATA_DIR / "metadata.json"

    try:
        db = FingerprintDatabase(str(db_path), str(meta_path))
    except FingerprintDatabaseError as exc:
        typer.echo(f"错误: {exc}", err=True)
        raise typer.Exit(code=2)

    # 分析代码
    token_positions = tokenize_code_with_lines(code, language)
    tokens = [token for token, _ in token_positions]
    hashes = compute_rolling_hash(tokens, k)

    # 比对指纹
    matches = []
    matched_count = 0
    for hash_value, start_idx, end_idx in hashes:
        if db.contains(hash_value):
            matched_count += 1
            source_info = db.get_source_info(hash_value)
            start_line = token_positions[start_idx][1]
            end_line = token_positions[end_idx - 1][1]
            matches.append(Match(
                hash_value=hash_value,
                start_line=start_line,
                end_line=end_line,
                source_info=source_info
            ))

    # 计算相似度
    similarity = matched_count / len(hashes) if hashes else 0.0

    result = ScanResult(
        file_path=file_path,
        total_hashes=len(hashes),
        matched_hashes=matched_count,
        similarity=similarity,
        matches=matches,
        threshold=threshold
    )

    # 输出结果
    if output_format == "json":
        typer.echo(format_json(result))
    elif output_format == "sarif":
        typer.echo(format_sarif(result))
    else:
        report_result(result)

    if fail_on_match and similarity >= threshold:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
