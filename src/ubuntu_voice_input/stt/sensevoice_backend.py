import logging
import os
import urllib.request
import tarfile
import wave
import numpy as np
import sherpa_onnx
from opencc import OpenCC

logger = logging.getLogger(__name__)

class SenseVoiceBackend:
    def __init__(self, model_dir="model", use_traditional=True):
        self.model_dir = model_dir
        self.model_name = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17"
        self.model_url = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{self.model_name}.tar.bz2"
        self.recognizer = None
        self.stream = None
        self.use_traditional = use_traditional
        
        # 初始化簡繁轉換器
        if self.use_traditional:
            self.cc = OpenCC('s2t')  # Simplified to Traditional
        else:
            self.cc = None
        
    def load_model(self):
        """載入 SenseVoice 模型"""
        # 下載模型（如果不存在）
        if not os.path.exists(self.model_dir):
            logger.info(f"下載 SenseVoice 模型...")
            urllib.request.urlretrieve(self.model_url, f"{self.model_name}.tar.bz2")
            logger.info("解壓縮...")
            with tarfile.open(f"{self.model_name}.tar.bz2", "r:bz2") as tar:
                tar.extractall()
            os.remove(f"{self.model_name}.tar.bz2")
            
            # Rename extracted directory to target model_dir
            if os.path.exists(self.model_name) and self.model_name != self.model_dir:
                os.rename(self.model_name, self.model_dir)
                
            logger.info("模型下載完成！")
        
        # 建立辨識器
        logger.info("載入 SenseVoice 模型...")
        self.recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
            model=f"{self.model_dir}/model.onnx",
            tokens=f"{self.model_dir}/tokens.txt",
            num_threads=4,
            debug=False,
            use_itn=True
        )
        logger.info("SenseVoice 模型載入成功！")
        
    def start_session(self):
        """開始新的辨識 session"""
        if self.recognizer is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        self.stream = self.recognizer.create_stream()
        
    def process_audio(self, audio_data: bytes) -> bool:
        """
        處理音訊資料
        
        Args:
            audio_data: 16-bit PCM 音訊資料 (bytes)
            
        Returns:
            bool: SenseVoice 是離線模型，總是回傳 False
        """
        if self.stream is None:
            raise RuntimeError("Session not started. Call start_session() first.")
            
        # 將 bytes 轉換為 float32 numpy array
        samples = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
        
        # 假設 16kHz 取樣率
        self.stream.accept_waveform(16000, samples)
        
        return False  # 離線模型，不會有中間結果
        
    def get_partial_result(self) -> str:
        """取得暫時辨識結果（SenseVoice 不支援）"""
        return ""
        
    def get_final_result(self) -> str:
        """取得最終辨識結果"""
        if self.stream is None:
            return ""
            
        self.recognizer.decode_stream(self.stream)
        text = self.stream.result.text
        
        # 簡轉繁
        if self.use_traditional and self.cc and text:
            text = self.cc.convert(text)
            
        return text
