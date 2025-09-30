cmake_minimum_required(VERSION 3.10)
project(executor)

# Thêm tất cả file nguồn
file(GLOB EXECUTOR_SRC
    src/*.cpp
)

# Tạo shared library
add_library(executor SHARED ${EXECUTOR_SRC})

# Thêm include directory nếu có
target_include_directories(executor PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)