#include <iostream>
#include <opencc/SimpleConverter.hpp>
#include <string>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    opencc::SimpleConverter converter("/usr/share/opencc/t2s.json");
    std::string line;
    while (std::getline(std::cin, line)) {
        std::cout << converter.Convert(line) << '\n';
    }
    return !(std::cin.eof() && std::cout.flush());
}
