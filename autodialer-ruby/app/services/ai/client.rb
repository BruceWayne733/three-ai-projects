require "net/http"
require "json"
require "uri"

module Ai
  class Client
    API_URL = "https://api.perplexity.ai/chat/completions".freeze

    class << self
      def chat(messages:, response_format: nil, model: default_model)
        payload = {
          model: model,
          messages: messages.map { |msg| { role: msg[:role], content: msg[:content] } },
          temperature: ENV.fetch("PERPLEXITY_TEMPERATURE", 0.2).to_f
        }
        # Perplexity currently ignores JSON schema, so we include instructions inline instead.
        if response_format.present?
          payload[:messages].unshift(
            role: "system",
            content: "Always respond with valid JSON that matches the provided schema."
          )
        end

        uri = URI(API_URL)
        http = Net::HTTP.new(uri.host, uri.port)
        http.use_ssl = true

        request = Net::HTTP::Post.new(uri)
        request["Authorization"] = "Bearer #{api_key}"
        request["Content-Type"] = "application/json"
        request.body = payload.to_json

        response = http.request(request)
        unless response.is_a?(Net::HTTPSuccess)
          raise "Perplexity API error (#{response.code}): #{response.body}"
        end

        JSON.parse(response.body)
      end

      def default_model
        ENV.fetch("PERPLEXITY_MODEL", "pplx-7b-online")
      end

      private

      def api_key
        ENV.fetch("PERPLEXITY_API_KEY").to_s.strip
      end
    end
  end
end

