"""只读查询投放后台的覆盖更新 URL，分段核对 APK；不安装、不保存响应或安装包。"""
import argparse
import ipaddress
import json
import re
import struct
import subprocess
import zipfile
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener


def query(path, interface):
    cmd = ['curl.exe', '-q', '--noproxy', '*', '-fsS', '--max-time', '15']
    if interface:
        cmd += ['--interface', str(interface)]
    # 任务响应含与下载无关的敏感字段。只在内存中筛选，不打印或缓存整份响应。
    r = subprocess.run(cmd + ['http://bp-api.shinet-inc.com/bp/app/' + path], capture_output=True)
    if r.returncode:
        raise RuntimeError(f'后台请求失败（curl {r.returncode}），请确认办公网和所选网卡')
    data = json.loads(r.stdout)
    if data.get('code') != 0:
        raise RuntimeError('后台未返回成功状态，请在有权限的投放后台核对')
    return data['result']


def find_links(product, args):
    pid, code = product['id'], product['name']
    seen = set()
    for page in range(1, args.pages + 1):
        data = query(f'walle/task/list?pageNo={page}&productionId={pid}', args.interface)
        rows = data['result']
        for task in sorted(rows, key=lambda t: t['id'], reverse=True):
            if (task['productionId'], task['productionName']) != (pid, code):
                raise RuntimeError('后台返回了其他产品的任务，停止筛选')
            tid, version = task['id'], task['version'].strip()
            if tid in seen:
                continue
            if not seen:
                print(f'  首条任务 {tid} · {version}（不代表所选渠道版本）')
            seen.add(tid)
            if task['state'] != 2 or task['replaceUpdateState'] != 2:
                continue
            if re.search('test|shenhe|测试|审核', version, re.I):
                continue
            links = []
            for row in query(f'walle/oss/replaceUpdate/apkUrlsV2?taskId={tid}', args.interface):
                url = row['url']
                u = urlsplit(url)
                if (u.scheme, u.netloc, u.query, u.fragment) != ('https', 'toufang.shinet.cn', '', ''):
                    continue
                parts = u.path.split('/')
                if len(parts) != 5 or parts[1:3] != ['app', code] or not parts[4].endswith('.apk'):
                    continue
                channel = parts[3]
                if args.channel.lower() in channel.lower() and not re.search('test|shenhe', channel, re.I):
                    links.append((channel, url, row.get('updateDate', '未知')))
            if links:
                print(f'  匹配任务 {tid} · {version} · 第 {page} 页')
                return links
        # totalSize 可能是全站任务数，不用它判断单个产品是否还有下一页。
        if not rows or len(rows) < data['pageSize']:
            break
    raise RuntimeError(f'已查 {len(seen)} 条任务，未找到符合条件的覆盖链接；请人工核对，不自动换渠道')


class RemoteAPK:
    """只读 ZIP 目录、清单及渠道标记所在片段；服务器忽略 Range 时停止。"""
    def __init__(self, url):
        self.url = url
        self.http = build_opener(ProxyHandler({}))
        with self.http.open(Request(url, method='HEAD'), timeout=12) as r:
            if r.geturl() != url or r.status != 200:
                raise ValueError('地址跳转或不可用')
            self.size = int(r.headers['Content-Length'])
            self.etag = r.headers.get('ETag')
        self.pos = 0
        self.blocks = []

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def seekable(self):
        return True

    def read(self, n=-1):
        start = self.pos
        end = self.size if n < 0 else min(self.size, start + n)
        if not 0 <= start <= end <= self.size or end - start > 6 * 1024 * 1024:
            raise ValueError('APK 分段范围异常')
        for lo, hi, block in self.blocks:
            if lo <= start and end <= hi:
                self.pos = end
                return block[start-lo:end-lo]
        lo = max(0, end - 65536) if end == self.size else start
        hi = min(self.size, max(end, lo + 65536))
        req = Request(self.url, headers={'Range': f'bytes={lo}-{hi-1}', 'Accept-Encoding': 'identity'})
        with self.http.open(req, timeout=12) as r:
            if (r.status != 206 or r.geturl() != self.url or r.headers.get('ETag') != self.etag
                    or r.headers.get('Content-Range') != f'bytes {lo}-{hi-1}/{self.size}'):
                raise ValueError('分段响应不符或文件已变更')
            block = r.read(hi-lo+1)
            if len(block) != hi-lo:
                raise ValueError('未取得完整分段')
        self.blocks.append((lo, hi, block))
        return self.read(n)


def manifest_fields(data):
    # Android 二进制 XML：只取 manifest 和 application 的直接字符串属性。
    def u32(pos):
        return struct.unpack_from('<I', data, pos)[0]

    def string(index):
        p = pool + u32(pool + 20) + u32(pool + header + 4 * index)
        if u32(pool + 16) & 0x100:
            for _ in range(2):  # UTF-16 字符数和 UTF-8 字节数
                p += 2 if data[p] & 128 else 1
            return data[p:data.index(0, p)].decode('utf8')
        length = struct.unpack_from('<H', data, p)[0]
        if length >= 32768:
            raise ValueError('清单字符串过长')
        return data[p+2:p+2+2*length].decode('utf-16le')

    i, pool, header, fields = 8, 0, 0, {}
    while i < len(data):
        tag, h, length = struct.unpack_from('<HHI', data, i)
        if length < 8 or i + length > len(data):
            raise ValueError('清单结构异常')
        if tag == 1:
            pool, header = i, h
        if tag == 0x102 and string(u32(i+20)) in ('manifest', 'application'):
            offset, step, count = struct.unpack_from('<HHH', data, i+24)
            for j in range(count):
                p = i + 16 + offset + step*j
                key = string(u32(p+4))
                if key in ('package', 'versionName', 'label') and data[p+15] == 3:
                    fields[key] = string(u32(p+16))
            if string(u32(i+20)) == 'application':
                break
        i += length
    return fields


def check_apk(url, name, channel):
    apk = RemoteAPK(url)
    if apk.read(4) != b'PK\x03\x04':
        raise ValueError('不是 ZIP/APK')
    with zipfile.ZipFile(apk) as z:
        info = z.getinfo('AndroidManifest.xml')
        if info.file_size > 4 * 1024 * 1024:
            raise ValueError('清单过大')
        fields = manifest_fields(z.read(info))
        apk.seek(z.start_dir - 65536)
        tail = apk.read(65536)
    channels = set(re.findall(rb'"channel"\s*:\s*"([a-zA-Z0-9._-]+)"', tail))
    if channels != {channel.encode()} or fields.get('label') != name:
        raise ValueError('包内应用名或渠道不符，或无法直接读出')
    return f"{fields['package']} · 包内 {fields['versionName']} · {apk.size:,} 字节"


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names', nargs='+', help='安卓产品全名，多个名称用空格分隔')
    parser.add_argument('--channel', default='ks', help='渠道目录包含的字样，默认 ks')
    parser.add_argument('--pages', type=int, default=3, choices=range(1, 6), help='每款最多查几页')
    parser.add_argument('--interface', type=ipaddress.IPv4Address, help='可选：本机已授权办公网网卡的 IPv4')
    args = parser.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+', args.channel):
        parser.error('请填写明确的渠道标识')
    try:
        products = query('production/list', args.interface)
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        raise SystemExit(f'未取得产品列表：{exc}')
    failed = False
    for name in dict.fromkeys(args.names):
        print(name, flush=True)
        try:
            matches = [p for p in products if p.get('remark') == name and not p['name'].lower().endswith('ios')]
            if len(matches) != 1:
                raise RuntimeError(f'精确匹配 {len(matches)} 项，请先确认安卓产品 ID')
            product = matches[0]
            print(f"  产品 {product['id']} · {product['name']}")
            for channel, url, updated in find_links(product, args):
                print(f'  候选 {channel} · 链接更新 {updated} · {url}', flush=True)
                print('  包内名称、渠道匹配 · ' + check_apk(url, name, channel))
        except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError, struct.error, zipfile.BadZipFile) as exc:
            failed = True
            print(f'  待人工核验：{exc}')
    raise SystemExit(int(failed))
