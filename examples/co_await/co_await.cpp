#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <vector>
#include <chrono>
#include "Awaitable.h"
#include <thread> 

using namespace executor;

/**
 * Simulate fetching user data
 */
Task<std::string> fetchUser(std::shared_ptr<EventLoop> looper, int userId) {
    co_await looper->awaitDelay(100); // Simulate network delay
    
    std::string userData = co_await looper->awaitWork([userId]() -> std::string {
        std::cout << "Fetching user " << userId << " from database..." << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(200));
        return "User" + std::to_string(userId);
    });
    
    co_return userData;
}

/**
 * Process user data
 */
Task<std::string> processUser(std::shared_ptr<EventLoop> looper, const std::string& userData) {
    std::string processed = co_await looper->awaitWork([userData]() -> std::string {
        std::cout << "Processing " << userData << "..." << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(150));
        return "Processed_" + userData;
    });
    
    co_return processed;
}

/**
 * Complex workflow with error handling
 */
Task<void> complexWorkflow(std::shared_ptr<EventLoop> looper) {
    try {
        std::cout << "\n=== Complex Workflow ===" << std::endl;
        
        std::vector<std::string> results;
        
        // Process multiple users concurrently (simulate)
        for (int i = 1; i <= 3; ++i) {
            std::cout << "Starting workflow for user " << i << std::endl;
            
            // Fetch user
            std::string user = co_await fetchUser(looper, i);
            
            // Process user
            std::string processed = co_await processUser(looper, user);
            
            results.push_back(processed);
            
            std::cout << "Completed workflow for: " << processed << std::endl;
        }
        
        // Final processing
        co_await looper->awaitWork([&results]() {
            std::cout << "Final processing of " << results.size() << " users" << std::endl;
            for (const auto& result : results) {
                std::cout << "  - " << result << std::endl;
            }
        });
        
        std::cout << "Complex workflow completed successfully!" << std::endl;
        
    } catch (const std::exception& e) {
        std::cout << "Error in complex workflow: " << e.what() << std::endl;
    }
}

/**
 * Error handling example
 */
Task<void> errorHandlingExample(std::shared_ptr<EventLoop> looper) {
    std::cout << "\n=== Error Handling Example ===" << std::endl;
    
    bool hasError = false;
    std::string errorMessage;
    
    try {
        // This will throw an exception
        int result = co_await looper->awaitWork([]() -> int {
            std::cout << "This work will fail..." << std::endl;
            throw std::runtime_error("Simulated error in background work");
            return 42;
        });
        
        std::cout << "This should not be reached: " << result << std::endl;
        
    } catch (const std::exception& e) {
        hasError = true;
        errorMessage = e.what();
        // ❌ co_await is NOT allowed here
    }
    
    // ✅ co_await OUTSIDE the catch block
    if (hasError) {
        std::cout << "Caught expected error: " << errorMessage << std::endl;
        
        // Recovery work
        co_await looper->awaitDelay(100);
        std::cout << "Recovery completed" << std::endl;
    }
}

int main() {
    std::cout << "=== Executor Advanced Coroutine Example ===" << std::endl;
    
    auto looper = std::make_shared<EventLoop>();
    
    // Start all tasks
    auto complexTask = complexWorkflow(looper);
    complexTask.start();
    
    auto errorTask = errorHandlingExample(looper);
    errorTask.start();
    
    // ✅ ONLY wait for tasks to complete, do NOT call looper->loop()
    auto startTime = std::chrono::steady_clock::now();
    while ((!complexTask.done() || !errorTask.done()) && 
           std::chrono::steady_clock::now() - startTime < std::chrono::seconds(15)) {        
        // ❌ REMOVE THIS LINE: if (!looper->loop()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
        // ❌ REMOVE: }
    }
    
    // ✅ Exit the looper when done
    looper->exit();
    
    std::cout << "\nAll examples completed!" << std::endl;
}