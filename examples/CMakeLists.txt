cmake_minimum_required(VERSION 3.20)
project(executor_examples)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# cmake -DCMAKE_BUILD_TYPE=Debug ..  (enable DEBUG macro)
# cmake -DCMAKE_BUILD_TYPE=Release .. (disable DEBUG macro)
set(CMAKE_CXX_FLAGS_DEBUG "${CMAKE_CXX_FLAGS_DEBUG} -DDEBUG")

if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fcoroutines -std=c++20")
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fcoroutines-ts -std=c++20")
endif()

include_directories(../include)

set(EXECUTOR_SRC
    ../src/EventLoop.cpp
    ../src/EventQueue.cpp
    ../src/Promise.cpp
    ../src/Handler.cpp
    ../src/Message.cpp
    ../src/State.cpp
    ../src/Buffer.cpp
    ../src/TimerManager.cpp  
    ../src/Timer.cpp  
)

# Debug options
option(ENABLE_TIMER_DEBUG "Enable Timer debug logging" OFF)
option(ENABLE_EVENTLOOP_DEBUG "Enable EventLoop debug logging" OFF)
option(ENABLE_EventQueue_DEBUG "Enable EventQueue debug logging" OFF)
option(ENABLE_ALL_DEBUG "Enable all debug logging" OFF)

# ✅ FIX: Adjust logic so multiple components can be enabled
if(ENABLE_ALL_DEBUG)
    add_compile_definitions(
        TIMER_DEBUG_ENABLED=1
        EVENTLOOP_DEBUG_ENABLED=1
        EventQueue_DEBUG_ENABLED=1
    )
    message(STATUS "All debug logging ENABLED")
else()
    # Enable individual components
    if(ENABLE_TIMER_DEBUG)
        add_compile_definitions(TIMER_DEBUG_ENABLED=1)
        message(STATUS "Timer debug logging ENABLED")
    endif()
    
    if(ENABLE_EVENTLOOP_DEBUG)
        add_compile_definitions(EVENTLOOP_DEBUG_ENABLED=1)
        message(STATUS "EventLoop debug logging ENABLED")
    endif()
    
    if(ENABLE_EventQueue_DEBUG)
        add_compile_definitions(EventQueue_DEBUG_ENABLED=1)
        message(STATUS "EventQueue debug logging ENABLED")
    endif()
endif()

# ================= HTTP SERVICE OPTIONS =================
option(ENABLE_HTTP_SERVICE "Build standalone async HttpService using libcurl multi" ON)

if(ENABLE_HTTP_SERVICE)
    find_package(CURL REQUIRED)
    # HttpService library
    add_library(http_service
        ../src/http/HttpService.cpp
    )
    target_include_directories(http_service PUBLIC ../include)
    target_link_libraries(http_service PRIVATE CURL::libcurl pthread)
    target_compile_definitions(http_service PRIVATE HTTP_SERVICE_VERBOSE=1)
    # Usage example (request.cpp)
    add_executable(http_request http/request.cpp ${EXECUTOR_SRC})
    target_link_libraries(http_request PRIVATE http_service)

    add_executable(multi_clients http/multi_clients.cpp ${EXECUTOR_SRC})
    target_link_libraries(multi_clients PRIVATE http_service)
    
endif()

# Show what's enabled
if(NOT ENABLE_ALL_DEBUG AND NOT ENABLE_TIMER_DEBUG AND NOT ENABLE_EVENTLOOP_DEBUG AND NOT ENABLE_EventQueue_DEBUG)
    message(STATUS "Production build - no debug logging")
endif()



# add_executable(timer_load timer_load.cpp ${EXECUTOR_SRC})
# target_link_libraries(timer_load pthread)

# add_executable(fetch_data fetch_data.cpp ${EXECUTOR_SRC})
# target_link_libraries(fetch_data pthread)

# add_executable(post_work post_work.cpp ${EXECUTOR_SRC})
# target_link_libraries(post_work pthread)

# add_executable(handle_message handle_message.cpp ${EXECUTOR_SRC})
# target_link_libraries(handle_message pthread)

# add_executable(fetch_data_OOP fetch_data_OOP.cpp ${EXECUTOR_SRC})
# target_link_libraries(fetch_data_OOP pthread)

# add_executable(timer timer.cpp ${EXECUTOR_SRC})
# target_link_libraries(timer pthread)

# add_executable(timer_bind timer_bind.cpp ${EXECUTOR_SRC})
# target_link_libraries(timer_bind pthread)

# add_executable(timer_lambda timer_lambda.cpp ${EXECUTOR_SRC})
# target_link_libraries(timer_lambda pthread)

# add_executable(exception_out exception_out.cpp ${EXECUTOR_SRC})
# target_link_libraries(exception_out pthread)

# add_executable(exception_throw exception_throw.cpp ${EXECUTOR_SRC})
# target_link_libraries(exception_throw pthread)

# add_executable(exception_fetch exception_fetch.cpp ${EXECUTOR_SRC})
# target_link_libraries(exception_fetch pthread)

# add_executable(exception_zero exception_zero.cpp ${EXECUTOR_SRC})
# target_link_libraries(exception_zero pthread)

# add_executable(timer_vector timer_vector.cpp ${EXECUTOR_SRC})
# target_link_libraries(timer_vector pthread)

# add_executable(task_runner task_runner.cpp ${EXECUTOR_SRC})
# target_link_libraries(task_runner pthread)

# add_executable(response_time response_time.cpp ${EXECUTOR_SRC})
# target_link_libraries(response_time pthread)

# add_executable(sw all_test.cpp ${EXECUTOR_SRC})
# target_link_libraries(sw pthread)

# add_executable(co_await_example co_await.cpp ${EXECUTOR_SRC})
# target_link_libraries(co_await_example pthread)

# add_executable(fetch_coawait fetch_coawait.cpp ${EXECUTOR_SRC})
# target_link_libraries(fetch_coawait pthread)

# add_executable(coawait_simple coawait_simple.cpp ${EXECUTOR_SRC})
# target_link_libraries(coawait_simple pthread)

# add_executable(coawait_exception co_await/exception_simple.cpp ${EXECUTOR_SRC})
# target_link_libraries(coawait_exception pthread)

# add_executable(co_exception_implicit co_await/exception_implicit.cpp ${EXECUTOR_SRC})
# target_link_libraries(co_exception_implicit pthread)

# add_executable(oop_exception co_await/oop_exception.cpp ${EXECUTOR_SRC})
# target_link_libraries(oop_exception pthread)

add_executable(pipeline_awaitpost userablity/pipeline_awaitpost.cpp ${EXECUTOR_SRC})
target_link_libraries(pipeline_awaitpost pthread)

add_executable(pipeline_message userablity/pipeline_message.cpp ${EXECUTOR_SRC})
target_link_libraries(pipeline_message pthread)

add_executable(pipeline_promise userablity/pipeline_promise.cpp ${EXECUTOR_SRC})
target_link_libraries(pipeline_promise pthread)