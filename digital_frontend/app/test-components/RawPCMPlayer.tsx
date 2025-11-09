"use client";

import React, { useEffect, useRef, useState } from "react";
import { getApiUrl } from "@/app/lib/config/api";

export default function RawPcmPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const scriptNodeRef = useRef<ScriptProcessorNode | null>(null);

  // 一个共享队列，用于存放已下载的 PCM 数据
  const pcmQueueRef = useRef<Float32Array[]>([]);

  const startPlaying = async () => {
    if (audioCtxRef.current) {
      audioCtxRef.current.close();
    }

    // 创建 AudioContext
    const audioCtx = new AudioContext({ sampleRate: 32000 });
    audioCtxRef.current = audioCtx;

    // 创建一个 ScriptProcessorNode
    // 第一个参数是 bufferSize，可自行调大调小，越小越实时，但越消耗CPU
    // 后面两个参数分别是输入、输出通道数(这里单声道输出就写1)
    const scriptNode = audioCtx.createScriptProcessor(4096, 1, 1);
    scriptNodeRef.current = scriptNode;

    // 当音频系统需要更多数据时，会调用这个回调
    scriptNode.onaudioprocess = (audioProcessingEvent) => {
      const outputBuffer = audioProcessingEvent.outputBuffer;
      const outputData = outputBuffer.getChannelData(0); // 单声道
      const bufferSize = outputData.length; // 通常是 4096

      // 清空本次的输出，防止出现残留噪音
      outputData.fill(0);

      // 如果队列里没有数据，直接 return，保持静音
      if (pcmQueueRef.current.length === 0) {
        return;
      }

      // 1) 从队列头部拿到一段 PCM
      let floatData = pcmQueueRef.current.shift();

      if (!floatData) {
        return;
      }

      // 2) 如果 floatData 比 bufferSize 小或刚好，则全部拷贝过去
      if (floatData.length <= bufferSize) {
        for (let i = 0; i < floatData.length; i++) {
          outputData[i] = floatData[i];
        }
      } else {
        // 3) 如果 floatData.length > bufferSize，需分割处理

        // 先把前 bufferSize 个样本拷贝到 outputData
        for (let i = 0; i < bufferSize; i++) {
          outputData[i] = floatData[i];
        }

        // 将剩余没拷贝的那部分切出来
        const leftover = floatData.slice(bufferSize);

        // 把这段 leftover 再放回队列的头部(或尾部)进行下一次播放
        // 这里选择放回“头部”，以便下一次 onAudioProcess 时优先播放剩余数据
        pcmQueueRef.current.unshift(leftover);
      }
    };

    // 将 ScriptProcessorNode 连接到扬声器输出
    scriptNode.connect(audioCtx.destination);

    // 发起 fetch 请求，读取 PCM 数据流
    const charId = "615b222f-3e46-4b37-9718-721d687fe10f";
    const prompt =
      "根据过年的传说，远古时代有一隻凶残年兽，每到岁末就会从海底跑出来吃人。" +
      "人们为了不被年兽吃掉，家家户户都会祭拜祖先祈求平安，也会聚在一起吃一顿丰盛的晚餐。" +
      "后来人们发现年兽害怕红色、噪音与火光，便开始在当天穿上红衣、门上贴上红纸、燃烧爆竹声，藉此把年兽赶走。" +
      "而这些之后也成为过年吃团圆饭、穿红衣、放鞭炮、贴春联的过年习俗。";

    const response = await fetch(
      getApiUrl("/get_stream_response_sound", "backend"),
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ char_id: charId, prompt: prompt }),
      }
    );
    if (!response.body) return;

    const reader = response.body.getReader();

    // 不断循环读取 chunk
    const readChunk = async () => {
      const { done, value } = await reader.read();
      if (done) {
        console.log("PCM 流读取结束");
        return;
      }
      if (value) {
        // value 是一个 Uint8Array，包含了部分 16-bit PCM
        // 把它转成 float32 的 [-1,1] 范围
        // 首先用 Int16Array 视图读取
        const int16View = new Int16Array(
          value.buffer,
          value.byteOffset,
          value.byteLength / 2
        );
        const float32 = new Float32Array(int16View.length);
        for (let i = 0; i < int16View.length; i++) {
          float32[i] = int16View[i] / 32768;
        }
        // push 到队列
        pcmQueueRef.current.push(float32);
      }
      // 继续读取
      await readChunk();
    };

    // 启动读取循环
    readChunk();

    setIsPlaying(true);
  };

  return (
    <div>
      <button onClick={startPlaying}>开始播放裸PCM流</button>
      {isPlaying && <p>正在播放...</p>}
    </div>
  );
}
