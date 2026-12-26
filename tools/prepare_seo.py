"""Build metadata from Git history; never invent publication dates or commit files."""
import datetime, json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
def modified(paths):
    value = subprocess.check_output(['git','log','-1','--format=%cI','--',*paths],cwd=ROOT,text=True).strip()
    return value or None

def main():
    # Article modification dates follow their individual content files, not shared layout changes.
    tracked = subprocess.check_output(['git','ls-files','-z','*.md','*.html'],cwd=ROOT,encoding='utf-8').split('\0')[:-1]
    sources = [ROOT / p for p in tracked
               if not p.startswith(('_includes/','_layouts/'))
               and (ROOT / p).read_text(encoding='utf-8').startswith('---')]
    metadata = {}
    for source in sources:
        if not source.is_file(): continue
        path = source.relative_to(ROOT).as_posix()
        dependencies = [path]
        if path in ('index.md','blog/index.md'):
            dependencies.append('_posts')
        if path == 'blog/index.md':
            dependencies.append('_data/blog_topics.yml')
        if path in ('index.md','opensource.md'):
            dependencies.append('_data/contributions.json')
        value = modified(dependencies)
        if value: metadata[path] = value
    target = ROOT / '_data/seo_dates.json'
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    revision = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    (ROOT / '_data/seo_build.json').write_text(json.dumps({'revision':revision}),encoding='utf-8')
    print('Git modification dates:',len(metadata))

if __name__ == '__main__': main()
