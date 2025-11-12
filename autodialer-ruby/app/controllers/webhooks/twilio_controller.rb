module Webhooks
  class TwilioController < ApplicationController
    skip_before_action :verify_authenticity_token
    before_action :validate_twilio_signature!, only: %i[status]

    def voice
      @campaign = Campaign.find(params[:campaign_id])
      @entry = @campaign.call_entries.find(params[:entry_id])
      script = @entry.campaign.script.presence || Ai::CallScriptGenerator.default_script(@campaign.name)

      DeepgramVoice.preload(script)

      host = ENV.fetch("APP_HOST", request.host_with_port)
      protocol = ENV.fetch("APP_PROTOCOL", request.protocol.delete_suffix("://"))

      audio_url = webhooks_twilio_audio_url(
        host: host,
        protocol: protocol,
        campaign_id: @campaign.id,
        entry_id: @entry.id
      )

      response = Twilio::TwiML::VoiceResponse.new do |r|
        r.play(audio_url)
        r.pause(length: 1)
        r.gather(numDigits: 1, action: "#", method: "POST") do |gather|
          gather.say("Press 1 to connect with our team or press 2 to repeat this message.", voice: "Polly.Aditi", language: "en-IN")
        end
        r.hangup
      end

      render xml: response.to_xml
    end

    def status
      entry = CallEntry.find_by(call_sid: params[:CallSid])
      return head :ok if entry.blank?

      case params[:CallStatus]
      when "completed"
        entry.mark_completed!(
          provider_status: params[:CallStatus],
          picked_up: params[:AnsweredBy] == "human",
          duration: params[:CallDuration].to_i
        )
      when "failed", "busy", "no-answer", "canceled"
        entry.mark_failed!(
          provider_status: params[:CallStatus],
          message: params[:ErrorMessage]
        )
      end

      head :ok
    end

    def audio
      campaign = Campaign.find(params[:campaign_id])
      entry = campaign.call_entries.find(params[:entry_id])
      script = entry.campaign.script.presence || Ai::CallScriptGenerator.default_script(campaign.name)

      audio_blob = DeepgramVoice.audio_for(script)

      send_data audio_blob,
                type: "audio/mpeg",
                disposition: "inline"
    rescue => e
      Rails.logger.error("[TwilioWebhook] audio render failed: #{e.message}")
      head :not_found
    end

    private

    def validate_twilio_signature!
      return true if ENV["SKIP_TWILIO_SIGNATURE"] == "true"

      validator = Twilio::Security::RequestValidator.new(ENV.fetch("TWILIO_AUTH_TOKEN"))
      request_url = request.original_url
      signature = request.headers["HTTP_X_TWILIO_SIGNATURE"].to_s
      params_hash = request.POST

      unless validator.validate(request_url, params_hash, signature)
        Rails.logger.warn("[TwilioWebhook] Signature validation failed for #{request_url}")
        head :unauthorized
      end
    end
  end
end

