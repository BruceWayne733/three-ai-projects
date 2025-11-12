module Ai
  class CommandRouter
    COMMAND_SCHEMA = {
      type: "object",
      properties: {
        intent: {
          type: "string",
          enum: %w[start_campaign queue_numbers call_number generate_script show_logs help]
        },
        phone_number: { type: "string" },
        numbers: {
          type: "array",
          items: { type: "string" }
        },
        campaign_id: { type: "integer" },
        campaign_name: { type: "string" },
        script_topic: { type: "string" },
        notes: { type: "string" }
      },
      required: %w[intent],
      additionalProperties: false
    }.freeze

    SYSTEM_PROMPT = <<~PROMPT
      You are an assistant for an autodialer web app. Translate natural language commands into structured intents.
      Only output JSON matching the provided schema. Use E.164 format (+91...) for phone numbers when possible.
      If unsure, set intent to "help".
    PROMPT

    def self.process(command_text)
      response = Ai::Client.chat(
        messages: [
          { role: "system", content: SYSTEM_PROMPT },
          { role: "user", content: command_text }
        ],
        response_format: {
          type: "json_schema",
          json_schema: {
            name: "command_schema",
            schema: COMMAND_SCHEMA
          }
        }
      )

      parsed = parse_response(response)
      execute(parsed)
    end

    def self.parse_response(response)
      raw = response.dig("choices", 0, "message", "content")
      if raw.is_a?(Array)
        fragment = raw.find { |item| item.is_a?(Hash) && item["text"].present? }
        raw = fragment["text"] if fragment
      end
      JSON.parse(raw.to_s).with_indifferent_access
    rescue JSON::ParserError => e
      Rails.logger.error("[Ai::CommandRouter] Failed to parse response: #{e.message}")
      { intent: "help", notes: "Unable to parse response" }.with_indifferent_access
    end
    private_class_method :parse_response

    def self.execute(payload)
      case payload[:intent]
      when "call_number"
        manual_call(payload[:phone_number], payload[:notes])
      when "queue_numbers"
        create_campaign(payload)
      when "start_campaign"
        start_campaign(payload[:campaign_id])
      when "generate_script"
        generate_script(payload)
      when "show_logs"
        { status: :ok, message: "Redirect to dashboard", redirect_to: Rails.application.routes.url_helpers.root_path }
      else
        { status: :unknown, message: "Sorry, I need more details." }
      end
    end
    private_class_method :execute

    def self.manual_call(phone_number, notes = nil)
      if phone_number.blank?
        return { status: :error, message: "No target number provided." }
      end

      campaign = Campaign.create!(
        name: "AI single call #{Time.current.to_i}",
        description: notes,
        script: Ai::CallScriptGenerator.generate(topic: notes.presence || "generic greeting")
      )
      campaign.queue_numbers!(numbers: [phone_number])
      campaign.start!
      {
        status: :queued,
        message: "Dialer queued a call to #{phone_number}",
        campaign_id: campaign.id
      }
    end
    private_class_method :manual_call

    def self.create_campaign(payload)
      name = payload[:campaign_name].presence || "AI Campaign #{Time.current.to_i}"
      numbers = Array(payload[:numbers]).presence
      return { status: :error, message: "No numbers detected. Please include phone numbers." } if numbers.blank?

      campaign = Campaign.create!(
        name: name,
        description: payload[:notes],
        script: Ai::CallScriptGenerator.generate(topic: payload[:notes].presence || name)
      )
      campaign.queue_numbers!(numbers:)
      {
        status: :queued,
        message: "Numbers queued for campaign #{campaign.name}",
        campaign_id: campaign.id
      }
    end
    private_class_method :create_campaign

    def self.start_campaign(campaign_id)
      campaign = Campaign.find(campaign_id)
      campaign.start!
      {
        status: :started,
        message: "Campaign #{campaign.name} is starting.",
        campaign_id: campaign.id
      }
    end
    private_class_method :start_campaign

    def self.generate_script(payload)
      script = Ai::CallScriptGenerator.generate(topic: payload[:script_topic].presence || "generic outreach")
      {
        status: :ok,
        script: script
      }
    end
    private_class_method :generate_script
  end
end

