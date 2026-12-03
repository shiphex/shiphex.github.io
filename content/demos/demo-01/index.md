---
title: "ESP32 语音唤醒：从麦克风到关键词识别"
date: 2026-12-03T21:00:00+08:00
draft: false
weight: 10
tags: ["ESP32", "端侧 AI", "TFLite Micro", "I2S"]
categories: ["微交付"]
summary: >-
  ESP32 + I2S 麦克风 + TFLite Micro 的端侧语音唤醒最小闭环：硬件清单、实测指标、
  核心代码与踩坑总结。
description: "一个可复现的端侧语音唤醒最小闭环：ESP32 + I2S 麦克风 + 轻量关键词识别模型。"
ShowToc: true
TocOpen: false
ShowReadingTime: true
ShowCodeCopyButtons: true
---

> 微交付 #01 · 一个可复现的端侧语音唤醒最小闭环：ESP32 + I2S 麦克风 + 轻量关键词识别模型。

## 1. 硬件 / 环境清单

| 类别 | 型号 / 版本 | 说明 |
| --- | --- | --- |
| 主控 | ESP32-S3 DevKitC-1（8 MB PSRAM） | 支持 I2S 与向量指令 |
| 麦克风 | INMP441（I2S 数字麦克风） | 24 bit，采样率 16 kHz |
| 开发环境 | ESP-IDF v5.2 | `idf.py` 构建与烧录 |
| 模型工具 | TensorFlow Lite Micro | 关键词分类模型（int8 量化） |
| 上位机 | Python 3.11 + PyTorch / ONNX | 训练、导出与量化 |

接线（I2S 输入）：

```text
INMP441 VDD  -> 3V3
INMP441 GND  -> GND
INMP441 L/R  -> GND        # 选择左声道
INMP441 SCK  -> GPIO14     # BCLK
INMP441 WS   -> GPIO15     # LRCLK
INMP441 SD   -> GPIO32     # DIN
```

{{< alert type="warning" title="接线注意" >}}
INMP441 为 3.3 V 器件，切勿接 5 V；L/R 引脚必须明确拉高或拉低，悬空会导致声道数据错位。
{{< /alert >}}

## 2. 实机演示

![ESP32 语音唤醒实机演示](demo-01-demo.gif)

*演示内容：说出唤醒词后板载 LED 点亮、串口输出置信度。替换为自己的录屏 GIF 时，保持文件名一致或同步修改上方图片路径即可。*

## 3. 核心指标

| 指标 | 本方案 | 备注 |
| --- | --- | --- |
| 模型大小 | ~48 KB（int8） | 可直接放入内部 Flash |
| 单次推理时延 | ~18 ms | 240 MHz，单帧 1 s 音频 |
| 峰值 RAM 占用 | ~120 KB | 含音频环形缓冲与 TFLM arena |
| 唤醒准确率 | 92%（安静环境） | 自建 200 条测试集，待补充噪声场景 |
| 端到端响应 | < 300 ms | 从说完唤醒词到 LED 点亮 |

> 以上为示例数据，请以你的实测结果替换，并记录测试条件（采样率、麦克风增益、环境噪声）。

## 4. 核心步骤

### 4.1 采集音频

```c
// 初始化 I2S，16 kHz / 16 bit / 单声道
i2s_chan_config_t chan_cfg = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
i2s_new_channel(&chan_cfg, NULL, &rx_handle);

i2s_std_config_t std_cfg = {
    .clk_cfg  = I2S_STD_CLK_DEFAULT_CONFIG(16000),
    .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT,
                                                   I2S_SLOT_MODE_MONO),
    .gpio_cfg = {
        .bclk = GPIO_NUM_14,
        .ws   = GPIO_NUM_15,
        .din  = GPIO_NUM_32,
        .mclk = I2S_GPIO_UNUSED,
    },
};
i2s_channel_init_std_mode(rx_handle, &std_cfg);
i2s_channel_enable(rx_handle);
```

### 4.2 特征提取与推理

1. 每 30 ms 取一帧，做预加重、汉明窗与 512 点 FFT。
2. 40 维 Mel 滤波器组 → 取对数 → 拼接为 1 s 特征图。
3. 输入 int8 量化模型，得到各关键词置信度。
4. 连续 3 帧超过阈值才触发，抑制误唤醒。

```cpp
// 简化示意：读取一帧并推理
int16_t audio_frame[kFrameSamples];
size_t bytes_read = 0;
i2s_channel_read(rx_handle, audio_frame, sizeof(audio_frame), &bytes_read, portMAX_DELAY);

feature_extract(audio_frame, features);
quantize(features, input_tensor);

if (interpreter->Invoke() != kTfLiteOk) {
    ESP_LOGE(TAG, "invoke failed");
    return;
}

const float score = dequantize(output_tensor, kWakeWordIndex);
if (score > kThreshold) {
    gpio_set_level(LED_GPIO, 1);
}
```

### 4.3 构建与烧录

```bash
idf.py set-target esp32s3
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

## 5. 踩坑总结

- **I2S 采样率漂移**：主从时钟配置不一致会导致音频断续，确认 ESP32 为 master、麦克风为 slave。
- **PSRAM 未启用**：模型 arena 放在内部 RAM 时会 OOM，开启 `CONFIG_SPIRAM` 并调整放置策略。
- **量化精度下降**：只量化权重不够，需用代表性音频做校准集，否则唤醒率明显掉点。
- **误唤醒偏高**：单帧阈值判定过于敏感，加入多帧投票与静音门限后显著改善。

## 6. 后续计划

- [ ] 补充不同信噪比下的唤醒率测试
- [ ] 尝试 8 kHz 采样率以进一步降低算力
- [ ] 增加 OTA 更新模型的能力
