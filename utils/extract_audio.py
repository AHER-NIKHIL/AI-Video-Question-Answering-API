import ffmpeg

def extract_audio(input_video: str, output_audio: str, start_time: float = 0.0, end_time: float = None) -> dict:
    try:
        if end_time:
            duration = end_time - start_time
            if duration <= 0:
                return {"success": False, "message": "End time must be greater than start time."}
            ffmpeg.input(input_video, ss=start_time, t=duration).output(output_audio, format='wav').run(overwrite_output=True)
        else:
            
            ffmpeg.input(input_video).output(output_audio, format='wav').run(overwrite_output=True)

        return {"success": True, "message": f"Audio extracted successfully into '{output_audio}'."}

    except ffmpeg.Error as e:
        return {"success": False, "message": f"FFmpeg error: {e.stderr.decode()}"}
    except Exception as e:
        return {"success": False, "message": str(e)}
