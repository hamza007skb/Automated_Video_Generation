# import ffmpeg

# def concat_with_transition(video1, video2, output="output.mp4", duration=1):
#     v1 = ffmpeg.input(video1)
#     v2 = ffmpeg.input(video2)

#     # Scale both videos to same resolution and framerate
#     v1 = v1.filter("scale", 720, 1280).filter("fps", fps=30)
#     v2 = v2.filter("scale", 720, 1280).filter("fps", fps=30)

#     # Apply crossfade transition
#     (
#         ffmpeg
#         .filter([v1, v2], "xfade",
#                 transition="fade",
#                 duration=duration,
#                 offset=5)   # start fade at 5s into video1
#         .output(output, vcodec="libx264", acodec="aac", strict="-2")
#         .run(overwrite_output=True)
#     )

# # Example usage
# concat_with_transition("videos/video_1.mp4", "videos/video_2.mp4", "stitched.mp4")


import ffmpeg
import os

def concat_with_transition(video1, video2, output="output.mp4", duration=1, offset=5):
    # Get video information
    v1_info = ffmpeg.probe(video1)
    v2_info = ffmpeg.probe(video2)
    
    # Extract video streams info
    v1_video_info = next(s for s in v1_info['streams'] if s['codec_type'] == 'video')
    v2_video_info = next(s for s in v2_info['streams'] if s['codec_type'] == 'video')
    
    # Get original dimensions
    v1_width = int(v1_video_info['width'])
    v1_height = int(v1_video_info['height'])
    v2_width = int(v2_video_info['width'])
    v2_height = int(v2_video_info['height'])
    
    # Calculate target dimensions (maintain 9:16 aspect ratio)
    target_height = 1280
    target_width = int(target_height * 9 / 16)
    
    # Create input streams
    v1 = ffmpeg.input(video1)
    v2 = ffmpeg.input(video2)
    
    # Process video streams (scale and maintain aspect ratio)
    v1_video = (
        v1.video
        .filter('scale', target_width, target_height, force_original_aspect_ratio='decrease')
        .filter('pad', target_width, target_height, -1, -1)
        .filter('fps', fps=30)
        .filter('settb', '1/30')
    )
    
    v2_video = (
        v2.video
        .filter('scale', target_width, target_height, force_original_aspect_ratio='decrease')
        .filter('pad', target_width, target_height, -1, -1)
        .filter('fps', fps=30)
        .filter('settb', '1/30')
    )
    
    # Apply crossfade transition to video
    video_output = ffmpeg.filter(
        [v1_video, v2_video], 
        'xfade',
        transition='fade',
        duration=duration,
        offset=offset
    )
    
    # Process audio without transition - simply concatenate
    # Trim first audio to end at the transition point
    audio1 = v1.audio.filter('atrim', end=offset)
    
    # Start second audio at the transition point
    audio2 = v2.audio.filter('asetpts', 'PTS-STARTPTS')
    
    # Concatenate the audio streams
    audio_output = ffmpeg.concat(audio1, audio2, v=0, a=1)
    
    # Output with both video and audio
    (
        ffmpeg
        .output(video_output, audio_output, output, 
                vcodec='libx264', acodec='aac', 
                pix_fmt='yuv420p', shortest=None)
        .overwrite_output()
        .run()
    )

# Example usage
concat_with_transition("final_video.mp4", "stitched.mp4", "final.mp4")