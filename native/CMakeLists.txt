cmake_minimum_required(VERSION 3.20)
project(screensnapper C)

set(CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

add_library(screensnapper SHARED
    src/capture.c
)

target_include_directories(screensnapper PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

if(MSVC)
    target_compile_options(screensnapper PRIVATE /W4)
else()
    target_compile_options(screensnapper PRIVATE -Wall -Wextra -Wpedantic)
endif()

target_link_libraries(screensnapper PRIVATE gdi32 user32)

install(TARGETS screensnapper RUNTIME DESTINATION bin)


