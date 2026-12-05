#include <algorithm>
#include <chrono>
#include <exception>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <sys/resource.h>

#include <libime/core/lattice.h>
#include <libime/core/segmentgraph.h>
#include <libime/core/userlanguagemodel.h>
#include <libime/pinyin/pinyincontext.h>
#include <libime/pinyin/pinyindictionary.h>
#include <libime/pinyin/pinyinime.h>

int main(int argc, char **argv) {
    if (argc != 4 && argc != 5) {
        std::cerr << "usage: sentence_bench <lm> <system.dict> <pinyin.txt> [extra.dict]\n";
        return 2;
    }

    try {
        const auto start = std::chrono::steady_clock::now();
        auto dict = std::make_unique<libime::PinyinDictionary>();
        dict->load(libime::PinyinDictionary::SystemDict, argv[2],
                   libime::PinyinDictFormat::Binary);
        if (argc == 5) {
            const auto extra = dict->dictSize();
            dict->addEmptyDict();
            dict->load(extra, argv[4], libime::PinyinDictFormat::Binary);
        }
        libime::PinyinIME ime(std::move(dict),
                              std::make_unique<libime::UserLanguageModel>(argv[1]));
        libime::PinyinContext context(&ime);
        std::ifstream input(argv[3], std::ios::binary);
        if (!input) {
            throw std::runtime_error("Cannot open the pinyin cache");
        }
        const auto decodeStart = std::chrono::steady_clock::now();
        std::string pinyin;
        size_t rows = 0;
        size_t inputRejected = 0;
        size_t noFullCandidate = 0;
        while (std::getline(input, pinyin)) {
            ++rows;
            context.clear();
            if (!context.type(pinyin) || context.userInput() != pinyin) {
                ++inputRejected;
                std::cout << '\n';
                continue;
            }
            const auto &candidates = context.candidates();
            const auto top = std::ranges::find_if(candidates, [&](const auto &candidate) {
                const auto &sentence = candidate.sentence();
                return !sentence.empty() && sentence.back()->to()->index() == pinyin.size();
            });
            if (top == candidates.end()) {
                ++noFullCandidate;
                std::cout << '\n';
                continue;
            }
            const auto result = top->toString();
            if (result.empty() || result.find_first_of("\r\n") != std::string::npos) {
                throw std::runtime_error("Candidate does not fit the line-based output format");
            }
            std::cout << result << '\n';
        }
        if (!input.eof() || input.bad() || !std::cout.flush()) {
            throw std::runtime_error("Incomplete decoder input or output");
        }
        const auto end = std::chrono::steady_clock::now();
        rusage usage{};
        if (getrusage(RUSAGE_SELF, &usage) != 0) {
            throw std::runtime_error("Cannot read decoder peak RSS");
        }
        std::cerr << "{\"rows\":" << rows
                  << ",\"input_rejected\":" << inputRejected
                  << ",\"no_full_candidate\":" << noFullCandidate
                  << ",\"load_s\":" << std::chrono::duration<double>(decodeStart - start).count()
                  << ",\"decode_s\":" << std::chrono::duration<double>(end - decodeStart).count()
                  << ",\"wall_s\":" << std::chrono::duration<double>(end - start).count()
                  << ",\"peak_rss_kib\":" << usage.ru_maxrss << "}\n";
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
