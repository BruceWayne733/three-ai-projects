class TwilioVoice
  class << self
    def dial(to:, script: nil, campaign_id:, entry_id:)
      client.calls.create(
        from: caller_id,
        to: to,
        url: voice_url(campaign_id:, entry_id:),
        status_callback: status_callback_url,
        status_callback_event: %w[initiated ringing answered completed],
        machine_detection: "Enable"
      )
    end

    def client
      @client ||= Twilio::REST::Client.new(account_sid, auth_token)
    end

    private

    def account_sid
      ENV.fetch("TWILIO_ACCOUNT_SID")
    end

    def auth_token
      ENV.fetch("TWILIO_AUTH_TOKEN")
    end

    def caller_id
      ENV.fetch("TWILIO_CALLER_ID")
    end

    def host
      ENV.fetch("APP_HOST", "localhost:3000")
    end

    def protocol
      ENV.fetch("APP_PROTOCOL", "https")
    end

    def voice_url(campaign_id:, entry_id:)
      Rails.application.routes.url_helpers.webhooks_twilio_voice_url(
        host: host,
        protocol: protocol,
        campaign_id:,
        entry_id:
      )
    end

    def status_callback_url
      Rails.application.routes.url_helpers.webhooks_twilio_status_url(
        host: host,
        protocol: protocol
      )
    end
  end
end

