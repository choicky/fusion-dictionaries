cmake_minimum_required(VERSION 3.16)
project(sentence_bench LANGUAGES CXX)

find_package(LibIMEPinyin REQUIRED)
add_executable(sentence_bench sentence_bench.cpp)
target_compile_features(sentence_bench PRIVATE cxx_std_20)
target_link_libraries(sentence_bench PRIVATE LibIME::Pinyin)
