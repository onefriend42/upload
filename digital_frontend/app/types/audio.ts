export interface AudioResponse {
  status: string;
  audio: string; // base64 encoded audio data
  msg: string;
}

export interface ChatWithVoiceResponse {
  text: string;
  emotion: number[];
  audio: string; // base64 encoded audio data
} 