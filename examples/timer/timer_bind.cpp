#include <iostream>
#include <memory>
#include <functional>
#include "EventLoop.h"
using namespace std::chrono_literals;
using namespace executor;


class MyClass {
public:
    void onTimeout(int value) {
        std::cout << "MyClass::onTimeout called with value: " << value << std::endl;
    }
};

int main() {
    auto looper = std::make_shared<EventLoop>();
    MyClass obj;

    // Use std::bind to bind the method and arguments
    auto timer = looper->addTimer(std::bind(&MyClass::onTimeout, &obj, 42), 2s);

    std::this_thread::sleep_for(3s);
    return 0;
}