#include "whisper.h"

#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

static void print_json_string(const std::string &text) {
    constexpr char hex[] = "0123456789abcdef";
    std::cout << '"';
    for (unsigned char c : text) {
        if (c == '"' || c == '\\') {
            std::cout << '\\' << c;
        } else if (c < 32) {
            std::cout << "\\u00" << hex[c >> 4] << hex[c & 15];
        } else {
            std::cout << c;
        }
    }
    std::cout << '"';
}

static std::vector<float> read_pcm(const std::string &path) {
    std::ifstream audio(path, std::ios::binary | std::ios::ate);
    auto size = audio.tellg();
    if (!audio || size <= 0 || size > 25 * 16000 * 2 || size % 2 != 0) {
        throw std::runtime_error("invalid PCM input: " + path);
    }
    std::vector<int16_t> input(static_cast<size_t>(size) / 2);
    audio.seekg(0);
    if (!audio.read(reinterpret_cast<char *>(input.data()), size)) {
        throw std::runtime_error("short PCM read: " + path);
    }
    std::vector<float> samples;
    samples.reserve(input.size());
    for (int16_t sample : input) {
        samples.push_back(sample / 32768.0f);
    }
    return samples;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        return 2;
    }
    auto context_params = whisper_context_default_params();
    context_params.use_gpu = true;
    context_params.flash_attn = true;
    std::unique_ptr<whisper_context, decltype(&whisper_free)> context(
        whisper_init_from_file_with_params(argv[1], context_params), whisper_free);
    if (!context) {
        return 3;
    }
    auto params = whisper_full_default_params(WHISPER_SAMPLING_BEAM_SEARCH);
    params.language = argv[2];
    params.translate = false;
    params.no_context = true;
    params.vad = false;
    params.n_threads = 4;
    params.beam_search.beam_size = 5;
    params.temperature = 0.0f;
    params.temperature_inc = 0.2f;
    params.no_speech_thold = 0.6f;
    params.logprob_thold = -1.0f;
    params.entropy_thold = 2.4f;
    params.print_progress = false;
    params.print_realtime = false;
    params.print_timestamps = false;
    params.print_special = false;
    try {
        for (int i = 3; i < argc; ++i) {
            auto samples = read_pcm(argv[i]);
            auto start = std::chrono::steady_clock::now();
            if (whisper_full(context.get(), params, samples.data(), samples.size()) != 0) {
                throw std::runtime_error("inference failed: " + std::string(argv[i]));
            }
            double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
            std::cout << "{\"elapsed_s\":" << seconds << ",\"segments\":[";
            for (int seg = 0; seg < whisper_full_n_segments(context.get()); ++seg) {
                if (seg > 0) {
                    std::cout << ',';
                }
                print_json_string(whisper_full_get_segment_text(context.get(), seg));
            }
            std::cout << "]}" << std::endl;
        }
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 4;
    }
}
