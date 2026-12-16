cmake_minimum_required(VERSION 3.10)
project(executor)

# Require C++20 (coroutines, std::coroutine_handle, etc.)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Add all source files
file(GLOB EXECUTOR_SRC
    src/*.cpp
)

# Create shared library
add_library(executor SHARED ${EXECUTOR_SRC})

# Add include directory if present
target_include_directories(executor PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)