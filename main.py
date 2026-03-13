import click
from converter import convert


@click.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("--output", "-o", default="output", show_default=True, help="Output directory")
@click.option("--format", "-f", "fmt", type=click.Choice(["markdown", "json"]), default="markdown", show_default=True, help="Output format")
def main(input_file, output, fmt):
    """Convert OpenAI export (conversations.json) to Claude-compatible format.

    INPUT_FILE: path to your OpenAI conversations.json export file.
    """
    count = convert(input_file, output, fmt)
    click.echo(f"Converted {count} conversations -> {output}/ ({fmt})")


if __name__ == "__main__":
    main()
