echo "Compiling diff.py 😏..."
pyinstaller --onefile \
    --add-data "$(python3 -c 'import python_redlines; print(python_redlines.__path__[0])')/dist/linux-x64-*.tar.gz:python_redlines/dist" \
    diff.py