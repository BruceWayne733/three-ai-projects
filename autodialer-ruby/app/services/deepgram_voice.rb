require "net/http"
require "uri"
require "json"
require "digest"

class DeepgramVoice
  CACHE_NAMESPACE = "deepgram_voice".freeze

  class << self
    def audio_for(text)
      clean_text = sanitize(text)
      raise ArgumentError, "Empty script" if clean_text.blank?

      Rails.cache.fetch(cache_key(clean_text), expires_in: cache_ttl) do
        synthesize(clean_text)
      end
    end

    def preload(text)
      audio_for(text)
      true
    rescue => e
      Rails.logger.warn("[DeepgramVoice] preload failed: #{e.message}")
      false
    end

    private

    def synthesize(text)
      uri = URI("https://api.deepgram.com/v1/speak?model=#{voice_model}")

      http = Net::HTTP.new(uri.host, uri.port)
      http.use_ssl = true

      request = Net::HTTP::Post.new(uri)
      request["Authorization"] = "Token #{api_key}"
      request["Content-Type"] = "application/json"
      request.body = { text: text }.to_json

      response = http.request(request)

      unless response.is_a?(Net::HTTPSuccess)
        raise "Deepgram TTS failed (#{response.code}): #{response.body}"
      end

      response.body
    end

    def voice_model
      ENV.fetch("DEEPGRAM_VOICE_MODEL", "aura-asteria-en")
    end

    def api_key
      ENV.fetch("DEEPGRAM_API_KEY").to_s.strip
    end

    def cache_key(text)
      digest = Digest::SHA256.hexdigest("#{voice_model}:#{text}")
      "#{CACHE_NAMESPACE}:#{digest}"
    end

    def cache_ttl
      ENV.fetch("DEEPGRAM_CACHE_TTL", 6.hours.to_i).to_i
    end

    private

    def sanitize(text)
      text.to_s
          .gsub(/\r\n?/, "\n")
          .gsub(/\n{2,}/, "\n")
          .strip
    end
  end
end

