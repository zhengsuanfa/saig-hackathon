#!/usr/bin/env python3
"""按 SAIG README 规范 v2 检查一个仓库的 README.md。绝不打印任何密钥值。

用法：
  readme_check.py <仓库目录> <材料包.json> <题号,题号,...> [选项]

  <材料包.json> 可以写完整路径；只写文件名时，到 --packet-dir 或环境变量 SAIG_PACKET_DIR 指定的目录里找。

选项：
  --packet-dir DIR     材料包目录（也可用环境变量 SAIG_PACKET_DIR）
  --videos FILE        视频链接表，每行「题号<TAB>链接」（也可用 SAIG_VIDEO_TSV）。
                       不给时找材料包同目录的「视频链接.tsv」；也找不到就用材料包里每题的 video 字段。
  --env FILE           要比对的 .env 文件，可以写多次（也可用 SAIG_ENV_FILES，多个用系统路径分隔符隔开）。
                       不给时只读被检查仓库自己的 .env*（不含 .env.example 之类的样例）。
  --outgoing REF       另外检查 REF..HEAD 之间新增的提交内容（推送前用，例如 origin/feat/saig-22）
  --strict-hero        把 taoxianju 式首屏（题图、评委路线、线上状态、界面预览）当成必须项

退出码：0 = OK，1 = 有问题，2 = 参数错误。
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote

SKELETON = ['一眼看懂', '真实接入 API 声明', '赛题对应', '功能亮点', '快速开始', '测试', '架构与目录',
            'SAIG 大模型与外部服务', '线上演示版', '安全、隐私与红线', '依赖与许可', '已知限制']
OPTIONAL_H2 = ['界面预览', '鸣谢', '附录']

# 禁用内容。只写通用模式，不写任何真实主机名。
FORBIDDEN = {
    '本机路径': r'/Users/[^/\s]+|/home/[^/\s]+/|/private/(tmp|var)/|scratch-workspaces|[A-Za-z]:\\Users\\',
    '局域网或 tailscale 地址': r'(?<![\d.])192\.168\.\d{1,3}\.\d{1,3}|(?<![\d.])100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}|[\w-]+\.ts\.net\b',
    '邮箱': r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+',
    '手机号': r'(?<!\d)1[3-9]\d{9}(?!\d)',
    '疑似密钥': (r'sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}'
               r'|xox[abprs]-[A-Za-z0-9-]{10,}|nfp_[A-Za-z0-9]{20,}|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----'),
    '钥匙串账户名写死': r'(?:find|add)-generic-password[^\n]*?-a\s+[\'"]?(?![$<{])[\w.-]{2,}',
}
# 这些邮箱是占位或公开的提交署名，不算个人信息
EMAIL_OK = re.compile(r'@(example\.(com|org|net)|[\w-]+\.(local|test|invalid|example))$|^(noreply|no-reply)@|^git@github\.com$', re.I)

ENV_EXAMPLE = re.compile(r'\.(example|sample|template|dist)$', re.I)
# 变量名含 KEYCHAIN 的是钥匙串条目名或账户名，不是密钥值，排除掉以免误报
SECRET_LINE = re.compile(r'\s*(?:export\s+)?(?![A-Za-z0-9_]*KEYCHAIN)([A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASS|PASSWORD)[A-Za-z0-9_]*)\s*=\s*(.+)', re.I)


def git(repo, *args, stdin=None):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', '-C', repo, *args], input=stdin,
                       capture_output=True, text=True)
    return r.stdout


def repo_env_files(repo):
    """仓库自己的 .env*：根目录和三层以内的子目录，跳过 .git、node_modules 和样例文件。"""
    out = []
    for dirpath, dirnames, filenames in os.walk(repo):
        depth = os.path.relpath(dirpath, repo).count(os.sep)
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'node_modules', '.venv', 'venv') and depth < 3]
        for f in filenames:
            if f.startswith('.env') and not ENV_EXAMPLE.search(f):
                out.append(os.path.join(dirpath, f))
    return out


def read_secret_values(files):
    """从 .env 里取出密钥类变量的值。只放在内存里比对，不打印、不写文件。"""
    vals = set()
    for f in files:
        try:
            with open(f, encoding='utf-8', errors='ignore') as fh:
                for line in fh:
                    m = SECRET_LINE.match(line)
                    if not m:
                        continue
                    v = m.group(2).strip()
                    if v.startswith('#'):
                        continue                      # 空值，后面跟的是行内注释
                    if v[:1] in ('"', "'"):
                        v = v[1:].split(v[0], 1)[0]
                    else:
                        v = v.split(' #', 1)[0].strip()
                    if len(v) >= 8:
                        vals.add(v)
        except OSError:
            pass
    return vals


def load_packet(arg, packet_dir):
    path = os.path.expanduser(arg)
    if not os.path.isfile(path) and packet_dir:
        path = os.path.join(os.path.expanduser(packet_dir), arg)
    if not os.path.isfile(path):
        sys.exit(f'找不到材料包：{arg}（可用 --packet-dir 或 SAIG_PACKET_DIR 指定目录）')
    with open(path, encoding='utf-8') as fh:
        return path, json.load(fh)


def pick_question(questions, q):
    for k in (q, q.zfill(2), q.lstrip('0')):
        if k in questions:
            return questions[k]
    return None


def load_videos(arg, packet_path):
    path = arg or os.environ.get('SAIG_VIDEO_TSV') or os.path.join(os.path.dirname(packet_path), '视频链接.tsv')
    path = os.path.expanduser(path)
    if not os.path.isfile(path):
        return None, None
    table = {}
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            if '\t' in line:
                k, v = line.rstrip('\n').split('\t', 1)
                table[k.strip().zfill(2)] = v.strip()
    return path, table


def main():
    ap = argparse.ArgumentParser(add_help=True, description='SAIG README 规范 v2 检查（不打印密钥值）')
    ap.add_argument('repo')
    ap.add_argument('packet')
    ap.add_argument('questions')
    ap.add_argument('--packet-dir', default=os.environ.get('SAIG_PACKET_DIR'))
    ap.add_argument('--videos')
    ap.add_argument('--env', action='append', default=[])
    ap.add_argument('--outgoing')
    ap.add_argument('--strict-hero', action='store_true')
    a = ap.parse_args()

    repo = os.path.abspath(os.path.expanduser(a.repo))
    qs = [q.strip() for q in a.questions.split(',') if q.strip()]
    readme_path = os.path.join(repo, 'README.md')
    if not os.path.isfile(readme_path):
        print(f'FAIL {os.path.basename(repo)}  没有 README.md')
        return 1
    readme = open(readme_path, encoding='utf-8').read()
    lines = readme.splitlines()
    problems, notes = [], []

    # 1. 骨架顺序、声明表、评审入口表
    h2 = [l[3:].strip() for l in lines if l.startswith('## ')]
    pos = [h2.index(w) if w in h2 else -1 for w in SKELETON]
    missing = [w for w, p in zip(SKELETON, pos) if p < 0]
    if missing:
        problems.append('缺少章节: ' + '、'.join(missing))
    elif pos != sorted(pos):
        problems.append('章节顺序不对: ' + ' > '.join(h2))
    extra = [h for h in h2 if h not in SKELETON + OPTIONAL_H2]
    if extra:
        notes.append('额外二级标题: ' + '、'.join(extra))
    if not any(l.startswith('# ') for l in lines[:30]):
        problems.append('前 30 行没有一级标题')
    if '| AI 能力 |' not in readme:
        problems.append('缺真实接入声明表（表头要有「| AI 能力 |」）')
    if '| 在线演示 |' not in readme:
        problems.append('缺评审入口表（要有「| 在线演示 |」一行）')
    if 'img.shields.io' not in readme:
        notes.append('没有徽章')

    # 1b. taoxianju 式首屏（默认只提示，--strict-hero 时算问题）
    hero = {
        '深浅色题图 <picture>': '<picture>' in readme[:3000],
        '评委 3 分钟路线 [!IMPORTANT]': '> [!IMPORTANT]' in readme,
        '线上状态 [!NOTE]': '> [!NOTE]' in readme,
        '界面预览一节': '界面预览' in h2,
    }
    lack = [k for k, ok in hero.items() if not ok]
    if lack:
        (problems if a.strict_hero else notes).append('首屏缺: ' + '、'.join(lack))

    # 2. 材料包 desc 原样收录、视频链接、在线演示网址
    packet_path, d = load_packet(a.packet, a.packet_dir)
    questions = d.get('questions', {})
    vpath, videos = load_videos(a.videos, packet_path)
    norm = lambda s: re.sub(r'\s+', '', s)
    nr = norm(readme)
    sites = set()
    for q in qs:
        item = pick_question(questions, q)
        if item is None:
            problems.append(f'材料包里没有 #{q}')
            continue
        for line in str(item.get('desc', '')).split('\n'):
            body = re.sub(r'^\s*\d+\.\s*', '', line)
            if body.strip() and norm(body) not in nr:
                problems.append(f'#{q} 说明未原样收录: {body[:30]}…')
        link = (videos or {}).get(q.zfill(2)) or item.get('video')
        if not link:
            notes.append(f'#{q} 没有视频链接可比对（视频链接表和材料包 video 字段都没有）')
        elif link not in readme:
            problems.append(f'#{q} 缺视频链接')
        site = item.get('site') or d.get('site')
        if site:
            sites.add(site)
        repo_url = item.get('repo') or d.get('repo')
        if repo_url:
            base = re.sub(r'/tree/.*$', '', repo_url.rstrip('/'))
            if base not in readme:
                notes.append(f'#{q} README 里没有仓库地址 {base}')
    for site in sorted(sites):
        if site not in readme:
            problems.append(f'缺在线演示网址 {site}')
    notes.append(f'视频链接表: {"已读" if vpath else "未提供"}')

    # 3. 禁用内容
    for k, p in FORBIDDEN.items():
        found = re.findall(p, readme) if k != '邮箱' else [m.group(0) for m in re.finditer(p, readme)]
        if k == '邮箱':
            found = [m for m in found if not EMAIL_OK.search(m)]
        if found:
            problems.append(f'README 含{k}（{len(found)} 处）')

    # 4. 真实密钥值（只统计命中数）
    env_files = list(a.env)
    if os.environ.get('SAIG_ENV_FILES'):
        env_files += [p for p in os.environ['SAIG_ENV_FILES'].split(os.pathsep) if p]
    env_files = [os.path.expanduser(p) for p in env_files]
    env_files += repo_env_files(repo)
    env_files = sorted(set(env_files))
    secrets = read_secret_values(env_files)
    blob = readme
    if a.outgoing:
        def added(text):
            return '\n'.join(l for l in text.splitlines() if not (l.startswith('-') and not l.startswith('---')))
        blob += added(git(repo, 'log', '-p', '--no-color', f'{a.outgoing}..HEAD'))
        blob += added(git(repo, 'diff', '--no-color', 'HEAD'))
    hits = sum(1 for s in secrets if s in blob)
    if hits:
        problems.append(f'README 或待推送内容命中真实密钥值 {hits} 个（不打印）')
    if secrets:
        tracked_hits = git(repo, 'grep', '-I', '-l', '-F', '-f', '/dev/stdin', 'HEAD', '--', stdin='\n'.join(secrets))
        if tracked_hits.strip():
            problems.append(f'HEAD 的已跟踪文件含真实密钥值：{len(tracked_hits.splitlines())} 个文件（不打印）')
    notes.append(f'密钥值比对 {len(secrets)} 个，来自 {len(env_files)} 个 .env 文件')

    # 5. 相对链接必须是已跟踪文件
    tracked = set(git(repo, 'ls-files').splitlines())
    dirs = set()
    for t in tracked:
        t = os.path.dirname(t)
        while t:
            dirs.add(t)
            t = os.path.dirname(t)
    links = re.findall(r'\]\(([^)\s]+)\)', readme) + re.findall(r'(?:src|srcset)="([^"]+)"', readme)
    rel = [u for u in links if not re.match(r'^(https?:|mailto:|#)', u)]
    bad = []
    for u in rel:
        p = unquote(os.path.normpath(re.sub(r'[#?].*$', '', u)))
        p = '' if p == '.' else p
        if p and p not in tracked and p.rstrip('/') not in dirs:
            bad.append(u)
    if bad:
        problems.append('链接到未跟踪文件: ' + ', '.join(bad[:8]) + (' …' if len(bad) > 8 else ''))
    notes.append(f'相对链接 {len(rel)} 个')
    notes.append(f'{len(lines)} 行' + ('（超过约 450 行的建议上限）' if len(lines) > 480 else ''))

    st = git(repo, 'status', '--porcelain', '--', 'README.md').strip()
    print(('OK  ' if not problems else 'FAIL') + f' {os.path.basename(repo)}  README状态[{st}]')
    for p in problems:
        print('  ✗', p)
    for n in notes:
        print('  ·', n)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
