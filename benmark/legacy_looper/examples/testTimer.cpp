#include "EventLoop.h"
#include "Handler.h"
#include "Message.h"
#include "TimerManager.h"
#include <memory>
#include <thread>
#include <chrono>
#include <iostream>

#define TIMER_MSG1 101
#define TIMER_MSG2 102

class MyHandler : public Handler {
public:
    MyHandler(std::shared_ptr<EventLoop>& looper) : Handler(looper) {}
    void handleMessage(const std::shared_ptr<Message>& msg) override {
        switch (msg->what) {
            case TIMER_MSG1:
                std::cout << "Timer 1 fired!\n";
                break;
            case TIMER_MSG2:
                std::cout << "Timer 2 fired!\n";
                break;
            default:
                std::cout << "Unknown message: " << msg->what << std::endl;
                break;
        }
    }
};

int main() {
    auto looper = std::make_shared<EventLoop>();
    auto handler = std::make_shared<MyHandler>(looper);
    TimerManager timerMgr(handler);

    std::thread loop_thread([&]() {
        looper->loop();
    });

    // Register 2 timers; each timer sends a different message to the handler on timeout
    timerMgr.startTimer(TIMER_MSG1, 1000); // 1 second
    timerMgr.startTimer(TIMER_MSG2, 2000); // 2 seconds

    std::this_thread::sleep_for(std::chrono::seconds(3));

    looper->exit();
    loop_thread.join();

    std::cout << "Main finished.\n";
    return 0;
}