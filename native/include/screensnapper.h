#ifndef SCREENSNAPPER_H
#define SCREENSNAPPER_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#ifdef _WIN32
#  ifdef SCREENSNAPPER_EXPORTS
#    define SS_API __declspec(dllexport)
#  else
#    define SS_API __declspec(dllimport)
#  endif
#else
#  define SS_API
#endif

typedef struct SS_CaptureHandle_t* SS_CaptureHandle;

typedef struct SS_Rect {
    int32_t left;
    int32_t top;
    int32_t right;
    int32_t bottom;
} SS_Rect;

typedef struct SS_Frame {
    uint8_t* pixels;  // BGRA
    int32_t width;
    int32_t height;
    int32_t stride;   // bytes per row
} SS_Frame;

SS_API SS_CaptureHandle ss_create(int32_t monitor_index);
SS_API void ss_destroy(SS_CaptureHandle handle);

SS_API int ss_get_screen_size(SS_CaptureHandle handle, int32_t* out_width, int32_t* out_height);
SS_API int ss_capture_full(SS_CaptureHandle handle, SS_Frame* out_frame);
SS_API int ss_capture_region(SS_CaptureHandle handle, SS_Rect rect, SS_Frame* out_frame);
SS_API void ss_free_frame(SS_Frame* frame);

#ifdef __cplusplus
}
#endif

#endif


