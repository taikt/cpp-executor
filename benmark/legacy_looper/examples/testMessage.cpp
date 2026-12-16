#include "EventLoop.h"
#include "Message.h"
#include "Handler.h"
#include <memory>
#include <thread>
#include <chrono>
#include <iostream>
#include <string>

// Define myhandler directly in this file
#define TEST1 1
#define TEST2 2

class myhandler : public Handler {
public:
    myhandler(std::shared_ptr<EventLoop>& looper) : Handler(looper) {}
    void handleMessage(const std::shared_ptr<Message>& msg) override {
        switch (msg->what) {
            case TEST1:
                std::cout << "receive test1\n";
                break;
            case TEST2:
                std::cout << "receive test2\n";
                break;
            default:
                break;
        }
    }
};

int main() {
    // Create EventLoop and myhandler
    auto looper = std::make_shared<EventLoop>();
    auto handler = std::make_shared<myhandler>(looper);

    // Start the loop thread
    std::thread loop_thread([&]() {
        looper->loop();
    });

    // Send 2 test messages
    handler->sendMessage(handler->obtainMessage(TEST1));
    handler->sendMessage(handler->obtainMessage(TEST2));

    // Wait a bit for the messages to be processed
    std::this_thread::sleep_for(std::chrono::seconds(1));

    // Exit the loop and join the thread
    looper->exit();
    loop_thread.join();

    std::cout << "Main finished.\n";
    return 0;
}