#define SCREENSNAPPER_EXPORTS
#include "screensnapper.h"
#include <windows.h>
#include <stdlib.h>

typedef struct SS_CaptureHandle_t {
    HDC screen_dc;
    HDC mem_dc;
    HBITMAP dib;
    BITMAPINFO bmi;
    int32_t width;
    int32_t height;
    int32_t stride;
} SS_CaptureHandle_t;

static int ss_init_dib(SS_CaptureHandle_t* h, int32_t width, int32_t height) {
    ZeroMemory(&h->bmi, sizeof(BITMAPINFO));
    h->bmi.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    h->bmi.bmiHeader.biWidth = width;
    h->bmi.bmiHeader.biHeight = -height; // top-down DIB
    h->bmi.bmiHeader.biPlanes = 1;
    h->bmi.bmiHeader.biBitCount = 32;
    h->bmi.bmiHeader.biCompression = BI_RGB;
    h->stride = width * 4;
    if (h->dib) DeleteObject(h->dib);
    h->dib = CreateDIBSection(h->mem_dc, &h->bmi, DIB_RGB_COLORS, NULL, NULL, 0);
    if (!h->dib) return 0;
    SelectObject(h->mem_dc, h->dib);
    h->width = width;
    h->height = height;
    return 1;
}

SS_CaptureHandle ss_create(int32_t monitor_index) {
    // For simplicity use primary monitor; monitor_index reserved for future multi-monitor
    (void)monitor_index;
    SS_CaptureHandle_t* h = (SS_CaptureHandle_t*)calloc(1, sizeof(SS_CaptureHandle_t));
    if (!h) return NULL;
    h->screen_dc = GetDC(NULL);
    if (!h->screen_dc) { free(h); return NULL; }
    h->mem_dc = CreateCompatibleDC(h->screen_dc);
    if (!h->mem_dc) { ReleaseDC(NULL, h->screen_dc); free(h); return NULL; }

    int32_t width = GetSystemMetrics(SM_CXSCREEN);
    int32_t height = GetSystemMetrics(SM_CYSCREEN);
    if (!ss_init_dib(h, width, height)) {
        DeleteDC(h->mem_dc);
        ReleaseDC(NULL, h->screen_dc);
        free(h);
        return NULL;
    }
    return h;
}

void ss_destroy(SS_CaptureHandle handle) {
    if (!handle) return;
    if (handle->dib) DeleteObject(handle->dib);
    if (handle->mem_dc) DeleteDC(handle->mem_dc);
    if (handle->screen_dc) ReleaseDC(NULL, handle->screen_dc);
    free(handle);
}

int ss_get_screen_size(SS_CaptureHandle handle, int32_t* out_width, int32_t* out_height) {
    if (!handle || !out_width || !out_height) return 0;
    *out_width = handle->width;
    *out_height = handle->height;
    return 1;
}

static int ss_capture_impl(SS_CaptureHandle h, int32_t left, int32_t top, int32_t width, int32_t height, SS_Frame* out_frame) {
    if (!h || !out_frame) return 0;
    if (width <= 0 || height <= 0) return 0;
    if (h->width != width || h->height != height) {
        if (!ss_init_dib(h, width, height)) return 0;
    }

    if (!BitBlt(h->mem_dc, 0, 0, width, height, h->screen_dc, left, top, SRCCOPY | CAPTUREBLT)) {
        return 0;
    }

    void* bits = NULL;
    // Recreate DIB section pointer by calling GetDIBits with NULL bits to fill bmi
    // Then call again to copy to our allocated buffer
    BITMAPINFO bmi = h->bmi;
    int lines = GetDIBits(h->mem_dc, h->dib, 0, (UINT)height, NULL, &bmi, DIB_RGB_COLORS);
    if (lines == 0) return 0;

    size_t buffer_size = (size_t)h->stride * height;
    uint8_t* buffer = (uint8_t*)malloc(buffer_size);
    if (!buffer) return 0;

    lines = GetDIBits(h->mem_dc, h->dib, 0, (UINT)height, buffer, &bmi, DIB_RGB_COLORS);
    if (lines == 0) { free(buffer); return 0; }

    out_frame->pixels = buffer; // BGRA
    out_frame->width = width;
    out_frame->height = height;
    out_frame->stride = h->stride;
    return 1;
}

int ss_capture_full(SS_CaptureHandle handle, SS_Frame* out_frame) {
    if (!handle) return 0;
    return ss_capture_impl(handle, 0, 0, handle->width, handle->height, out_frame);
}

int ss_capture_region(SS_CaptureHandle handle, SS_Rect rect, SS_Frame* out_frame) {
    if (!handle) return 0;
    int32_t width = rect.right - rect.left;
    int32_t height = rect.bottom - rect.top;
    return ss_capture_impl(handle, rect.left, rect.top, width, height, out_frame);
}

void ss_free_frame(SS_Frame* frame) {
    if (!frame || !frame->pixels) return;
    free(frame->pixels);
    frame->pixels = NULL;
}


