from pathlib import Path
from typing import Optional

from greenroad.cli import db, tier1, tier2, tier3
from greenroad.core import utils
from loguru import logger
from typer import Context, Typer

app = Typer()


def entrypoint() -> None:
    app()


@app.callback()
def main(ctx: Context, conf: Optional[Path] = None) -> None:
    logger.info("Loading configs...")

    ctx.ensure_object(dict)
    ctx.obj["logger"] = logger
    ctx.obj["config"] = utils.get_configs(conf)


app.add_typer(db.group)
app.add_typer(tier1.group)
app.add_typer(tier2.group)
app.add_typer(tier3.group)

if __name__ == "__main__":
    entrypoint()
