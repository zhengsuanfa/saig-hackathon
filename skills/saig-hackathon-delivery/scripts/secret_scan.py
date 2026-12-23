#!/usr/bin/env python3
"""推送前的密钥扫描：在仓库当前文件和全部历史新增行里找真实密钥值和常见密钥格式。
只输出命中数，绝不打印密钥值。

用法：
  secret_scan.py <仓库目录> [<仓库目录> ...] [选项]

选项：
  --env FILE      要比对的 .env 文件，可写多次（也可用环境变量 SAIG_ENV_FILES，多个用系统路径分隔符隔开）。
                  不给时只读被扫描仓库自己的 .env*（不含 .env.example 之类的样例）。
                  建议把本机所有项目的 .env 都传进来：别的项目的密钥也不该出现在这个仓库里。
  --words FILE    私有词清单，一行一个（个人账户名、钥匙串条目名、真实姓名等）。只统计命中数，不打印。
  --refs MODE     比对哪些「当前文件」：all（默认，HEAD + 全部本地和远端分支）或 head（只看 HEAD）
  --where         另外列出命中位置（文件名、提交号），仍然不打印匹配到的内容

检查项：
  1. 真实密钥值：当前文件（工作区已跟踪文件 + 各分支）和全部历史的新增行
  2. 常见密钥格式：sk-、ghp_、github_pat_、AKIA、xox、私钥头、nfp_
     （含 test、fake、dummy 等字样的测试假密钥不计入，只报个数）
  3. .env 是否被 Git 跟踪（当前 / 历史上加过）
  4. 钥匙串账户名写死（security find-generic-password -a <字面值>、*KEYCHAIN_ACCOUNT 默认值）
  5. 私有词（--words）

结果：真实密钥值、密钥格式、当前跟踪 .env、当前文件里的钥匙串账户名或私有词 → FAIL（退出码 1）。
      只在历史里出现的钥匙串账户名、私有词、.env → WARN（清理要改写历史，由用户决定）。
"""
import argparse
import os
import re
import subprocess
import sys

FORMATS = {
    'sk-': r'sk-[A-Za-z0-9_-]{16,}',
    'ghp_': r'ghp_[A-Za-z0-9]{20,}',
    'github_pat_': r'github_pat_[A-Za-z0-9_]{20,}',
    'AKIA': r'AKIA[0-9A-Z]{16}',
    'xox': r'xox[abprs]-[A-Za-z0-9-]{10,}',
    '私钥头': r'-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----',
    'nfp_': r'nfp_[A-Za-z0-9]{20,}',
}
KEYCHAIN = [
    r'(?:find|add)-generic-password[^\n]*?-a\s+[\'"]?(?![$<{])[\w.-]{2,}',
    r'KEYCHAIN_ACCOUNT[^\n]{0,40}?(?:\|\||\?\?|:-|=)\s*[\'"](?![$<{])[\w.-]{2,}[\'"]',
]
# 测试里常见的假密钥（如 sk-test-…、sk-fake-…）。真实密钥是随机串，几乎不可能含这些词。
PLACEHOLDER = re.compile(r'test|fake|dummy|example|mock|placeholder|sample|wrong|not-a|deliberately|redact|unit|x{4,}|0{8,}', re.I)
ENV_EXAMPLE = re.compile(r'\.(example|sample|template|dist)$', re.I)
ENV_NAME = re.compile(r'(^|/)\.env(\.[^/]*)?$')
# 变量名含 KEYCHAIN 的是钥匙串条目名或账户名，不是密钥值，排除掉以免误报
SECRET_LINE = re.compile(r'\s*(?:export\s+)?(?![A-Za-z0-9_]*KEYCHAIN)([A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASS|PASSWORD)[A-Za-z0-9_]*)\s*=\s*(.+)', re.I)


def git(repo, *args, stdin=None):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', '-C', repo, *args], input=stdin,
                       capture_output=True, text=True, errors='replace')
    return r.stdout


def repo_env_files(repo):
    out = []
    for dirpath, dirnames, filenames in os.walk(repo):
        depth = os.path.relpath(dirpath, repo).count(os.sep)
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'node_modules', '.venv', 'venv') and depth < 3]
        for f in filenames:
            if f.startswith('.env') and not ENV_EXAMPLE.search(f):
                out.append(os.path.join(dirpath, f))
    return out


def read_secret_values(files):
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
                        continue
                    if v[:1] in ('"', "'"):
                        v = v[1:].split(v[0], 1)[0]
                    else:
                        v = v.split(' #', 1)[0].strip()
                    if len(v) >= 8:
                        vals.add(v)
        except OSError:
            pass
    return vals


def read_words(path):
    if not path:
        return set()
    if not os.path.isfile(os.path.expanduser(path)):
        sys.exit(f'私有词清单不存在：{path}（没有扫描，不能当作通过）')
    with open(os.path.expanduser(path), encoding='utf-8') as fh:
        return {w.strip() for w in fh if w.strip() and not w.startswith('#') and len(w.strip()) >= 2}


def is_env_file(p):
    return bool(ENV_NAME.search(p)) and not ENV_EXAMPLE.search(p)


def scan_repo(repo, secrets, words, refs_mode, where):
    name = os.path.basename(repo.rstrip('/'))
    if not os.path.isdir(os.path.join(repo, '.git')) and not git(repo, 'rev-parse', '--git-dir').strip():
        print(f'SKIP {name}：不是 Git 仓库')
        return 0
    refs = ['HEAD']
    if refs_mode == 'all':
        refs += [r for r in git(repo, 'for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/remotes').splitlines()
                 if not r.endswith('/HEAD')]
    shallow = git(repo, 'rev-parse', '--is-shallow-repository').strip() == 'true'

    # 当前文件：工作区已跟踪文件 + 每个分支的文件树
    current_text = {}   # 位置 -> 文本，只在内存里
    for f in git(repo, 'ls-files', '-z').split('\0'):
        p = os.path.join(repo, f)
        if f and os.path.isfile(p):
            try:
                with open(p, 'rb') as fh:
                    data = fh.read()
                if b'\0' not in data[:8000]:
                    current_text['工作区:' + f] = data.decode('utf-8', errors='replace')
            except OSError:
                pass
    blobs = {}   # 同一份内容（同一个 blob）只读一次
    for ref in refs:
        for ent in git(repo, 'ls-tree', '-r', '-z', ref).split('\0'):
            if '\t' not in ent:
                continue
            meta, f = ent.split('\t', 1)
            parts = meta.split()
            if len(parts) == 3 and parts[1] == 'blob':
                blobs.setdefault(parts[2], f'{ref}:{f}')
    if blobs:
        out = subprocess.run(['git', '-C', repo, 'cat-file', '--batch'], input=('\n'.join(blobs) + '\n').encode(),
                             capture_output=True).stdout
        i = 0
        while i < len(out):
            nl = out.index(b'\n', i)
            head = out[i:nl].split()
            i = nl + 1
            if len(head) < 3 or head[1] == b'missing':
                continue
            size = int(head[2])
            data = out[i:i + size]
            i += size + 1
            if size <= 5_000_000 and b'\0' not in data[:8000]:
                current_text[blobs[head[0].decode()]] = data.decode('utf-8', errors='replace')

    # 历史：全部提交的新增行（删除行不会新公开任何内容）
    hist_raw = git(repo, 'log', '--all', '-p', '-U0', '--no-color', '--no-ext-diff', '--format=@@commit %h')
    hist_added, commit = {}, None
    for line in hist_raw.splitlines():
        if line.startswith('@@commit '):
            commit = line[9:].strip()
        elif line.startswith('+') and not line.startswith('+++'):
            hist_added.setdefault(commit, []).append(line[1:])
    hist_text = {c: '\n'.join(ls) for c, ls in hist_added.items()}

    def count_values(texts, values):
        hit_vals, locs = set(), set()
        for loc, t in texts.items():
            for v in values:
                if v in t:
                    hit_vals.add(v)
                    locs.add(loc)
        return len(hit_vals), locs

    def count_regex(texts, patterns, skip=None):
        """返回（不同匹配串的个数，命中位置，被当成测试占位而跳过的个数）。匹配串只在内存里。"""
        found, skipped, locs = set(), set(), set()
        for loc, t in texts.items():
            for p in patterns:
                for m in re.finditer(p, t):
                    s = m.group(0)
                    if skip and skip.search(s):
                        skipped.add(s)
                        continue
                    found.add(s)
                    locs.add(loc)
        return len(found), locs, len(skipped)

    def count_words(texts, ws):
        hit, locs = set(), set()
        # 英文词按词边界匹配（避免 mac 命中 macOS）；含中文的词直接按子串匹配
        pats = {w: re.compile(r'(?<![A-Za-z0-9_])' + re.escape(w) + r'(?![A-Za-z0-9_])') if w.isascii() else None for w in ws}
        for loc, t in texts.items():
            for w in ws:
                if (pats[w].search(t) if pats[w] else w in t):
                    hit.add(w)
                    locs.add(loc)
        return len(hit), locs

    r = {}
    r['值·当前'] = count_values(current_text, secrets)
    r['值·历史'] = count_values(hist_text, secrets)
    r['格式·当前'] = count_regex(current_text, FORMATS.values(), PLACEHOLDER)
    r['格式·历史'] = count_regex(hist_text, FORMATS.values(), PLACEHOLDER)
    tracked_env = {f for ref in ['工作区'] + refs for f in
                   (git(repo, 'ls-files') if ref == '工作区' else git(repo, 'ls-tree', '-r', '--name-only', ref)).splitlines()
                   if is_env_file(f)}
    hist_env = {f for f in git(repo, 'log', '--all', '--diff-filter=A', '--name-only', '--format=').splitlines() if is_env_file(f)}
    r['env·当前'] = (len(tracked_env), tracked_env)
    r['env·历史'] = (len(hist_env), hist_env)
    r['钥匙串·当前'] = count_regex(current_text, KEYCHAIN)
    r['钥匙串·历史'] = count_regex(hist_text, KEYCHAIN)
    r['私有词·当前'] = count_words(current_text, words)
    r['私有词·历史'] = count_words(hist_text, words)

    fail_keys = ['值·当前', '值·历史', '格式·当前', '格式·历史', 'env·当前', '钥匙串·当前', '私有词·当前']
    warn_keys = ['env·历史', '钥匙串·历史', '私有词·历史']
    failed = [k for k in fail_keys if r[k][0]]
    warned = [k for k in warn_keys if r[k][0]]
    status = 'FAIL' if failed else ('WARN' if warned else 'OK  ')
    cells = '  '.join(f'{k}={r[k][0]}' for k in
                      ['值·当前', '值·历史', '格式·当前', '格式·历史', 'env·当前', 'env·历史', '钥匙串·当前', '钥匙串·历史', '私有词·当前', '私有词·历史'])
    ph = max(r['格式·当前'][2], r['格式·历史'][2])
    print(f'{status} {name}  {cells}  （分支 {len(refs)} 个，历史提交 {len(hist_text)} 个有新增行'
          f'{f"，测试占位 {ph} 个不计入" if ph else ""}{"，浅克隆" if shallow else ""}）')
    if where:
        for k in failed + warned:
            locs = sorted(r[k][1])
            print(f'    {k}: ' + ', '.join(locs[:12]) + (' …' if len(locs) > 12 else ''))
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description='推送前的密钥扫描（只输出命中数，不打印密钥值）')
    ap.add_argument('repos', nargs='+')
    ap.add_argument('--env', action='append', default=[])
    ap.add_argument('--words')
    ap.add_argument('--refs', choices=['all', 'head'], default='all')
    ap.add_argument('--where', action='store_true')
    a = ap.parse_args()

    extra = list(a.env)
    if os.environ.get('SAIG_ENV_FILES'):
        extra += [p for p in os.environ['SAIG_ENV_FILES'].split(os.pathsep) if p]
    extra = [os.path.expanduser(p) for p in extra]
    words = read_words(a.words)
    code = 0
    for repo in a.repos:
        repo = os.path.abspath(os.path.expanduser(repo))
        files = sorted(set(extra + repo_env_files(repo)))
        secrets = read_secret_values(files)
        print(f'· {os.path.basename(repo)}：比对 {len(secrets)} 个密钥值（来自 {len(files)} 个 .env 文件），私有词 {len(words)} 个')
        code |= scan_repo(repo, secrets, words, a.refs, a.where)
    print('说明：值 = 真实密钥值；格式 = 常见密钥格式；env = 被 Git 跟踪的 .env；钥匙串 = 写死的钥匙串账户名；私有词 = --words 清单')
    return code


if __name__ == '__main__':
    sys.exit(main())
