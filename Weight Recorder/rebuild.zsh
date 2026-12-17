cd "$HOME/Python Projects/Weight Recorder" || exit

source .venv/bin/activate

python -m py_compile main.py weight_record.py weight_recorder_gui.py && \
python -m PyInstaller --clean --noconfirm --windowed --name "Weight Recorder" --target-architecture arm64 main.py && \
ditto "dist/Weight Recorder.app" "/Applications/Weight Recorder.app" && \
open "/Applications/Weight Recorder.app"