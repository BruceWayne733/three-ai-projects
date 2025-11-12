module Ai
  class CallScriptGenerator
    SYSTEM_PROMPT = <<~PROMPT
      You create concise voice scripts for outbound autodialer campaigns targeting Indian audiences.
      Produce a script of 4-6 sentences, using simple English with optional Hindi words transliterated if helpful.
      End with a clear call-to-action. Do not include personal data.
    PROMPT

    def self.generate(topic:)
      response = Ai::Client.chat(
        messages: [
          { role: "system", content: SYSTEM_PROMPT },
          { role: "user", content: "Create a phone call script about: #{topic}" }
        ]
      )

      content = response.dig("choices", 0, "message", "content")
      if content.is_a?(Array)
        fragment = content.find { |item| item.is_a?(Hash) && item["text"].present? }
        content = fragment["text"] if fragment
      end
      content.to_s.presence || default_script(topic)
    rescue => e
      Rails.logger.error("[Ai::CallScriptGenerator] #{e.message}")
      default_script(topic)
    end

    def self.default_script(topic)
      <<~SCRIPT
        Namaste! This is an automated update regarding #{topic}. We hope you are doing well today.
        Press 1 if you would like to hear more details, or press 2 to connect with a representative.
        Dhanyavaad for your time.
      SCRIPT
    end
  end
end

