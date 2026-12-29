# 从产品名查安卓 APK 下载链接｜SOP

找体验包时，从[投放打包后台](http://toufang.shinet-inc.com/h5/pro/index.html#/uploadVersion/index)按产品名查任务，取后台返回的原始链接。**先定渠道，再选版本。** 做横向对比时优先找三款都有的渠道；如果要看某款最近的改动，另列新版本，别把两次体验记在同一行。

## 本次可用链接｜2026-12-25 核对

| 安卓产品（后台 ID） | 同系列渠道直链 | 包内版本 | 链接更新时间 | 匹配任务 |
| --- | --- | --- | --- | --- |
| 上车一起走（1360） | [下载 · ksdrscyqz01](https://toufang.shinet.cn/app/scyqz/ksdrscyqz01/ksdrscyqz01.apk) | 1.1.7 | 2026-12-22 | 18347 |
| 好车开不停（1696） | [下载 · ksdrhckbt01](https://toufang.shinet.cn/app/hckbt/ksdrhckbt01/ksdrhckbt01.apk) | 1.1.3 | 2026-10-26 | 17706 |
| 财运通达（1906） | [下载 · ksdrcytd01](https://toufang.shinet.cn/app/qzcytd/ksdrcytd01/ksdrcytd01.apk) | 1.1.2 | 2026-12-15 | 18286 |

《好车开不停》另有 [1.2.3 · hckbtttfbzy](https://toufang.shinet.cn/app/hckbt/hckbtttfbzy/hckbtttfbzy.apk)（任务 18388，2026-12-24 更新）。它和 1.1.3 的包名都是 `com.hxy.hckbt`，不要当成两个独立安装。建议先完成三款 `ksdr` 的对比，再单独复看 1.2.3；两次体验同时变了渠道和版本，差异不能只归因于版本。

四条链接均已分段读取 APK，核对应用名、包名、版本和渠道。未完整下载、验签或真机试玩。覆盖链接可在原地址换包，复测前重新查询。

## 方法一：直接查（推荐）

在工作日志根目录打开 PowerShell。连接有权限的公司办公网后运行[查产品链接.py](../03_模拟器及脚本/APK工具/查产品链接.py)，不需要安装额外 Python 包。

```powershell
$查包 = '.\03_模拟器及脚本\APK工具\查产品链接.py'
python $查包 上车一起走 好车开不停 财运通达 --channel ksdr
```

换产品时替换中文全名即可。不写 `--channel` 时按 `ks` 检索；指定 `--channel kssxh`、`--channel ksdr` 或其他标识，按渠道目录包含的字样筛选。脚本每款默认最多查 3 页，返回首个符合条件的任务中匹配的链接，不自动换渠道。需要向前查时可加 `--pages 5`。

**后台超时怎么办？** 本次浏览器能打开页面却显示 0 条，实际是产品列表请求超时。已确认本机 `WLAN` 是办公网时，可以只给这次查询指定办公网网卡，不改系统路由、代理或 VPN：

```powershell
$ip = (Get-NetIPAddress -InterfaceAlias 'WLAN' -AddressFamily IPv4 -AddressState Preferred | Select-Object -First 1).IPAddress
if (!$ip) { throw '没有找到办公网 IPv4，请先确认连接和网卡名' }
python $查包 上车一起走 好车开不停 财运通达 --channel ksdr --interface $ip
python $查包 好车开不停 --channel ttfbzy --interface $ip
```

看每款输出的“匹配任务”和“包内名称、渠道匹配”。只有“候选”或“待人工核验”时不要直接交付。没有权限、网络仍不通或产品重名时，先确认访问权限或产品 ID，不能按拼音猜链接。

## 方法二：在投放打包后台手动查

1. **确认产品。** 在“产品名称”里搜全名，确认安卓条目和产品 ID。例如《上车一起走》选 `1360 / scyqz`，不是 `1903 / scyqzios`。
2. **找可下载的任务。** 从新到旧看任务 ID、版本和渠道打包状态。只查看已完成任务的“下载覆盖更新URL”。不要点“覆盖更新”“非覆盖更新”或上传按钮，这些不是查链接。
3. **在弹窗中选渠道。** 看 URL 中产品代号后面的目录，复制完整原链，同时记录更新日期。不要直接取列表第一条，也不要把审核、测试或其他渠道包标成 KS。当前任务没有目标渠道就往前翻，注明匹配任务和首条任务的区别。《好车开不停》的 `ksdr` 就在第 2 页。
4. **核对实际文件。** 链接可能被多个任务共用。以 APK 里的 `versionName` 和 `channel` 为准，另记任务版本。例如《财运通达》首条是 `1.0.1-oppotest`；任务 18286 标为 `1.1.2-tt`，但其中一条链接的包内版本是 `1.1.2`，渠道是 `ksdrcytd01`。
5. **交付手机可用的原链。** 如需固定某个历史版本，可另查该任务现有的“下载非覆盖更新URL”，核实包内版本后再交付。没有对应包就标待确认，不拿局域网镜像、搜索站或其他渠道冒充。

### 只读查询对应关系

| 步骤 | 后台 GET 路径（相对 `/bp/app/`） | 只取这些信息 |
| --- | --- | --- |
| 产品 | `production/list` | `remark` 中文名 → `id`、`name` 产品代号 |
| 任务 | `walle/task/list?pageNo=页码&productionId=产品ID` | `result.result` 中的任务 ID、产品 ID、版本、完成状态；逐页核对，不把全站总数当单产品总数 |
| 原链 | `walle/oss/replaceUpdate/apkUrlsV2?taskId=任务ID` | `url`、`updateDate`；只读取已有结果 |

不保存任务接口原始响应，不转发含签名或凭据列的后台截图。查链接不需要下载整个 APK；只有需要证明两个完整安装包相同时才比较两份文件的 SHA-256。不要把新产品追加到 12 月 21 日固定九包清单。

**下次交付模板：** 产品名｜产品 ID / 匹配任务 ID｜包内版本｜渠道｜原始下载链接｜核对日期｜验证范围及例外。
