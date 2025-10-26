# Homebrew Formula for AIDA Desktop Assistant Suite
class Aida < Formula
  desc "AI Desktop Assistant Suite for automation and productivity"
  homepage "https://github.com/Sujith-2210/aida-desktop-suite"
  url "https://github.com/Sujith-2210/aida-desktop-suite/archive/v1.0.0.tar.gz"
  sha256 "your-sha256-hash-here"
  license "MIT"

  depends_on "python@3.9"

  def install
    # Install Python dependencies
    system "pip3", "install", "-r", "requirements.txt"
    
    # Install the application
    libexec.install Dir["*"]
    
    # Create wrapper script
    (bin/"aida").write <<~EOS
      #!/bin/bash
      cd "#{libexec}"
      exec python3 main.py "$@"
    EOS
  end

  test do
    system "#{bin}/aida", "--version"
  end
end