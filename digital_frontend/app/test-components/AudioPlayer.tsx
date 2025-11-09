"use client";

import { useState } from "react";
import { getApiUrl } from "@/app/lib/config/api";

export default function AudioPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);

  // TODO: 为测试接口暂时写死
  const charId = "615b222f-3e46-4b37-9718-721d687fe10f";
  const prompt =
    "根据过年的传说，远古时代有一隻凶残年兽，每到岁末就会从海底跑出来吃人。" +
    "人们为了不被年兽吃掉，家家户户都会祭拜祖先祈求平安，也会聚在一起吃一顿丰盛的晚餐。" +
    "后来人们发现年兽害怕红色、噪音与火光，便开始在当天穿上红衣、门上贴上红纸、燃烧爆竹声，藉此把年兽赶走。" +
    "而这些之后也成为过年吃团圆饭、穿红衣、放鞭炮、贴春联的过年习俗。";

  const fetchAudio = async () => {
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
    console.log("收到回复");

    const reader = response.body!.getReader();
    const audioContext = new AudioContext({ sampleRate: 32000 });
    while (true) {
      const { done, value } = await reader.read();
      if (done) {
        break;
      }
      console.log("收到一段数据");
      try {
        const audioBuffer = await audioContext.decodeAudioData(value.buffer);
        const source = audioContext.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(audioContext.destination);
        source.start();
        setIsPlaying(true);
      } catch (error) {
        console.warn("播放失败");
      }
    }
  };

  return (
    <div>
      <button onClick={fetchAudio}>播放音频</button>
      {isPlaying && <p>正在播放音频...</p>}
    </div>
  );
}

/*

export default function AudioPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);

  // TODO: 为测试接口暂时写死
  const charId = "615b222f-3e46-4b37-9718-721d687fe10f";
  const prompt =
    "根据过年的传说，远古时代有一隻凶残年兽，每到岁末就会从海底跑出来吃人。" +
    "人们为了不被年兽吃掉，家家户户都会祭拜祖先祈求平安，也会聚在一起吃一顿丰盛的晚餐。" +
    "后来人们发现年兽害怕红色、噪音与火光，便开始在当天穿上红衣、门上贴上红纸、燃烧爆竹声，藉此把年兽赶走。" +
    "而这些之后也成为过年吃团圆饭、穿红衣、放鞭炮、贴春联的过年习俗。";
  const fetchAudio = () => {
    // 使用 fetch 发送 POST 请求
    fetch("http://localhost:5000/get_stream_response_sound", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ char_id: charId, prompt: prompt }),
    }).then(async (response) => {
      console.log("收到一次回复");
      const reader = response.body!.getReader();
      const stream = new ReadableStream({
        start(controller) {
          function push() {
            reader.read().then(({ done, value }) => {
              if (done) {
                controller.close();
                return;
              }
              controller.enqueue(value);
              push();
            });
          }
          push();
        },
      });
      const streamReader = stream.getReader();
      while (true) {
        const { done, value } = await streamReader.read();
        if (done) {
          break;
        } else {
          //const arrayBuffer = await response.arrayBuffer();
          const audioContext = new AudioContext({ sampleRate: 32000 });
          const audioBuffer = await audioContext.decodeAudioData(value.buffer);
          const source = audioContext.createBufferSource();
          source.buffer = audioBuffer;
          source.connect(audioContext.destination);
          source.start(0);
          setIsPlaying(true);
          console.log("播放音频");
        }
      }

      /*
      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          console.log("退出");
          break;
        } else {
          const audioBuffer = await audioContext.decodeAudioData(value.buffer);
          const source = audioContext.createBufferSource();
          source.buffer = audioBuffer;
          source.connect(audioContext.destination);
          source.start(0);
          setIsPlaying(true);
          console.log("播放音频");
        }
      }
        */

/*const stream = new ReadableStream({
        start(controller) {
          function push() {
            reader.read().then(({ done, value }) => {
              if (done) {
                controller.close();
                return;
              }
              controller.enqueue(value);
              push();
            });
          }
          push();
        },
      });
      //const blob = new Blob([response.body], { type: "audio/wav" });
      //const url = URL.createObjectURL(blob);
      const audioStream = new Response(stream);
      audioStream.blob().then((blob) => {
        const audioUrl = URL.createObjectURL(blob);
        const audio = new Audio(audioUrl);
        audio.autoplay = true; // 自动播放音频
      });
    });
  };

  return (
    <div>
      <button onClick={fetchAudio}>播放音频</button>
      {isPlaying && <p>正在播放音频...</p>}
    </div>
  );
}

*/

/*

export default function AudioPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);

  const fetchAudio = async () => {
    // TODO: 为测试接口暂时写死
    const charId = "615b222f-3e46-4b37-9718-721d687fe10f";
    const prompt =
      "根据过年的传说，远古时代有一隻凶残年兽，每到岁末就会从海底跑出来吃人。" +
      "人们为了不被年兽吃掉，家家户户都会祭拜祖先祈求平安，也会聚在一起吃一顿丰盛的晚餐。" +
      "后来人们发现年兽害怕红色、噪音与火光，便开始在当天穿上红衣、门上贴上红纸、燃烧爆竹声，藉此把年兽赶走。" +
      "而这些之后也成为过年吃团圆饭、穿红衣、放鞭炮、贴春联的过年习俗。";

    // 使用 fetch 发送 POST 请求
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

    if (response.ok) {
      // 获取音频流
      const reader = response.body!.getReader();
      const sampleRate = 32000; // PCM 数据的采样率
      const audioContext = new (window.AudioContext ||
        window.webkitAudioContext)({ sampleRate });

      const stream = new ReadableStream({
        start(controller) {
          function push() {
            reader.read().then(({ done, value }) => {
              if (done) {
                controller.close();
                return;
              }
              controller.enqueue(value);
              push();
            });
          }
          push();
        },
      });

      // 创建一个音频 Blob 对象
      const audioBlob = new Blob([stream], { type: "audio/wav" });
      const audioUrl = URL.createObjectURL(audioBlob);

      // 使用 Web Audio API 解码和播放 PCM 数据
      const pcmArrayBuffer = await audioBlob.arrayBuffer();
      const audioBuffer = await audioContext.decodeAudioData(
        pcmArrayBuffer,
        (buffer) => {
          const source = audioContext.createBufferSource();
          source.buffer = buffer;
          source.connect(audioContext.destination);
          source.start();
          setIsPlaying(true);
        },
        (error) => {
          console.error("Audio decoding failed", error);
        }
      );
    } else {
      console.error("Audio fetch failed");
    }
  };

  return (
    <div>
      <button onClick={fetchAudio}>播放音频</button>
      {isPlaying && <p>正在播放音频...</p>}
    </div>
  );
}

*/

/*export default function AudioPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);

  const fetchAudio = async () => {
    //TODO: 为测试接口暂时写死
    const charId = "615b222f-3e46-4b37-9718-721d687fe10f";
    const prompt =
      "根据过年的传说，远古时代有一隻凶残年兽，每到岁末就会从海底跑出来吃人。" +
      "人们为了不被年兽吃掉，家家户户都会祭拜祖先祈求平安，也会聚在一起吃一顿丰盛的晚餐。" +
      "后来人们发现年兽害怕红色、噪音与火光，便开始在当天穿上红衣、门上贴上红纸、燃烧爆竹声，藉此把年兽赶走。" +
      "而这些之后也成为过年吃团圆饭、穿红衣、放鞭炮、贴春联的过年习俗。";

    // 使用 fetch 发送 POST 请求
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

    // 获取音频流
    const reader = response.body!.getReader();
    const stream = new ReadableStream({
      start(controller) {
        function push() {
          reader.read().then(({ done, value }) => {
            if (done) {
              controller.close();
              return;
            }
            controller.enqueue(value);
            push();
          });
        }
        push();
      },
    });

    // 创建一个流对象并播放
    const audioBlob = await new Response(stream).blob();
    const audioUrl = URL.createObjectURL(audioBlob);
    const audio = new Audio(audioUrl);
    audio.autoplay = true; // 自动播放音频

    setIsPlaying(true); // 设置播放状态
  };

  return (
    <div>
      <button onClick={fetchAudio}>播放音频</button>
      {isPlaying && <p>正在播放音频...</p>}
    </div>
  );
}*/

/*
"use client";

import React, { useEffect, useRef } from "react";

export default function AudioPlayer() {
  const audioRef = useRef(null);

  useEffect(() => {
    const fetchAudio = async () => {
      try {
        const response = await fetch(
          getApiUrl("/get_stream_response_sound", "backend"),
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              char_id: "615b222f-3e46-4b37-9718-721d687fe10f",
              prompt:
                "根据过年的传说，远古时代有一隻凶残年兽，每到岁末就会从海底跑出来吃人。" +
                "人们为了不被年兽吃掉，家家户户都会祭拜祖先祈求平安，也会聚在一起吃一顿丰盛的晚餐。" +
                "后来人们发现年兽害怕红色、噪音与火光，便开始在当天穿上红衣、门上贴上红纸、燃烧爆竹声，藉此把年兽赶走。" +
                "而这些之后也成为过年吃团圆饭、穿红衣、放鞭炮、贴春联的过年习俗。",
            }),
          }
        );

        if (!response.ok) {
          throw new Error("Network response was not ok");
        }

        const reader = response.body!.getReader();
        const stream = new ReadableStream({
          start(controller) {
            function push() {
              reader.read().then(({ done, value }) => {
                if (done) {
                  controller.close();
                  return;
                }
                controller.enqueue(value);
                push();
              });
            }
            push();
          },
        });

        const audioBlob = await new Response(stream).blob();
        const audioUrl = URL.createObjectURL(audioBlob);

        if (audioRef.current) {
          audioRef.current.src = audioUrl;
          audioRef.current.play();
        }
      } catch (error) {
        console.error("Error fetching audio:", error);
      }
    };

    fetchAudio();
  }, []);

  return <audio ref={audioRef} controls />;
}

*/
