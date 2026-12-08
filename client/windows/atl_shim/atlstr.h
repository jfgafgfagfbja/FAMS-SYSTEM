// Thay the toi thieu cho <atlstr.h> khi Visual Studio khong cai thanh phan "C++ ATL".
// flutter_secure_storage_windows chi dung hai lop doi chuoi CA2W va CW2A; CMakeLists.txt chi dua
// thu muc nay vao khi may khong co ATL that.
#pragma once

#include <windows.h>

#include <string>

class CA2W {
 public:
  explicit CA2W(const char* text, UINT code_page = CP_THREAD_ACP) {
    if (text == nullptr) return;
    const int length = ::MultiByteToWideChar(code_page, 0, text, -1, nullptr, 0);
    if (length <= 0) return;
    buffer_.resize(length);
    ::MultiByteToWideChar(code_page, 0, text, -1, buffer_.data(), length);
    m_psz = buffer_.data();
  }
  CA2W(const CA2W&) = delete;
  CA2W& operator=(const CA2W&) = delete;
  operator LPWSTR() const { return m_psz; }

  LPWSTR m_psz = nullptr;

 private:
  std::wstring buffer_;
};

class CW2A {
 public:
  explicit CW2A(const wchar_t* text, UINT code_page = CP_THREAD_ACP) {
    if (text == nullptr) return;
    const int length = ::WideCharToMultiByte(code_page, 0, text, -1, nullptr, 0, nullptr, nullptr);
    if (length <= 0) return;
    buffer_.resize(length);
    ::WideCharToMultiByte(code_page, 0, text, -1, buffer_.data(), length, nullptr, nullptr);
    m_psz = buffer_.data();
  }
  CW2A(const CW2A&) = delete;
  CW2A& operator=(const CW2A&) = delete;
  operator LPSTR() const { return m_psz; }

  LPSTR m_psz = nullptr;

 private:
  std::string buffer_;
};
