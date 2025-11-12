class CampaignDialerJob < ApplicationJob
  queue_as :default

  def perform(campaign_id)
    campaign = Campaign.find(campaign_id)
    return unless campaign.status.in?(%w[queued running])

    next_entry = campaign.call_entries.pending.first
    if next_entry.blank?
      campaign.mark_completed_if_needed!
      return
    end

    dial_entry(next_entry)

    # Schedule the next call after a short delay to avoid flooding
    CampaignDialerJob.set(wait: ENV.fetch("DIALER_INTERVAL_SECONDS", 10).to_i.seconds)
                     .perform_later(campaign_id)
  end

  private

  def dial_entry(entry)
    unless entry.safe_to_dial?
      entry.update!(status: "skipped", notes: "Number blocked for safety in development")
      return
    end

    script = entry.campaign.script.presence ||
             Ai::CallScriptGenerator.default_script(entry.campaign.name)

    DeepgramVoice.preload(script)

    response = TwilioVoice.dial(
      to: entry.phone_number,
      script: script,
      campaign_id: entry.campaign_id,
      entry_id: entry.id
    )

    entry.mark_dialing!(sid: response.sid)
  rescue => e
    Rails.logger.error("[CampaignDialerJob] Failed to dial entry #{entry.id}: #{e.message}")
    entry.mark_failed!(provider_status: "error", message: e.message)
  end
end

