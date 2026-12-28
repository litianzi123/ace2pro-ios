# ace2pro-ios

OnePlus Ace 2 Pro (PJA110 / SM8550) 的 UniXNU (iOS 27) 电脑端构建实验仓：`board/` 是 PJA110 板仓（UniXNU device 配置 + dts + 从 xigua 同硬件参考补来的 scripts/patches），`.github/workflows/build-pja110.yml` 在 GitHub 托管 macOS runner 上编 `pja110.dtb` 并尝试编 UniXNU 内核，产物与日志作为 Actions artifact 上传。不含手机操作、不含降级、不含任何凭据或个人数据。
