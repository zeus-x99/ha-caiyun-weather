# 彩云天气

适用于 Home Assistant 的自定义天气集成。每个地点生成一个天气实体，显示当前天气、气温、湿度、气压、能见度和风况，可用于原生天气预报卡片。集成每 10 分钟请求一次彩云 v2.6 综合天气接口，获取最多 24 小时和 5 天的预报，实际长度取决于套餐。[官方接口文档](https://docs.caiyunapp.com/weather-api/v2/v2.6/6-weather.html)

## 安装与配置

1. 打开 HACS，进入右上角菜单的「自定义存储库」，填写 `https://github.com/zeus-x99/ha-caiyun-weather`，类别选择「集成」。
2. 在 HACS 下载「彩云天气」，然后重启 Home Assistant。
3. 打开「设置 → 设备与服务 → 添加集成」，搜索「彩云天气」。输入地点名称和经纬度。中国大陆使用 GCJ-02 坐标，其余地区使用 WGS84。
4. 使用 Token 时，只填写「Token 或 App Key」。使用签名认证时，填写 App Key 和对应的 App Secret。[彩云开放平台](https://platform.caiyunapp.com)

手动安装时，将仓库中的 `custom_components/caiyun_weather` 目录复制到 Home Assistant 配置目录的 `custom_components/` 下，重启后从第 3 步继续。
