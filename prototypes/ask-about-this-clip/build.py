"""Bundle the downloaded Ableton SDK and package the prototype with Ableton's CLI."""
import argparse
import pathlib
import shutil
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("sdk", type=pathlib.Path, help="SDK beta.2 dist/index.cjs")
parser.add_argument("cli", type=pathlib.Path, help="installed ableton-extensions-cli executable")
parser.add_argument("output", type=pathlib.Path)
args = parser.parse_args()
source = pathlib.Path(__file__).parent
with tempfile.TemporaryDirectory() as temp:
    root = pathlib.Path(temp)
    shutil.copyfile(source / "manifest.json", root / "manifest.json")
    (root / "dist").mkdir()
    sdk = args.sdk.read_text()
    entry = (source / "extension.cjs").read_text()
    bundle = entry.replace("require('./sdk.cjs')", f"((exports) => {{\n{sdk}\nreturn exports;\n}})({{}})")
    (root / "dist" / "extension.cjs").write_text(bundle)
    subprocess.run([str(args.cli.resolve()), "package", "-o", str(args.output.resolve())],
                   cwd=root, check=True)
