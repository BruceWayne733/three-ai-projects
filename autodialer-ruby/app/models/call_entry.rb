class CallEntry < ApplicationRecord
  belongs_to :campaign

  STATUSES = %w[queued dialing completed failed skipped].freeze

  validates :phone_number, presence: true
  validates :status, inclusion: { in: STATUSES }

  scope :pending, -> { where(status: "queued") }
  scope :recent, -> { order(updated_at: :desc) }

  def mark_dialing!(sid:)
    update!(status: "dialing", call_sid: sid, dialed_at: Time.current)
  end

  def mark_completed!(provider_status:, picked_up:, duration:)
    update!(
      status: "completed",
      provider_status: provider_status,
      picked_up: picked_up,
      duration_seconds: duration,
      completed_at: Time.current
    )
    campaign.increment_counters!(self)
    campaign.mark_completed_if_needed!
  end

  def mark_failed!(provider_status:, message: nil)
    update!(
      status: "failed",
      provider_status: provider_status,
      notes: message,
      completed_at: Time.current
    )
    campaign.increment_counters!(self)
    campaign.mark_completed_if_needed!
  end

  def safe_to_dial?
    ENV["ALLOW_REAL_DIALS"] == "true" || phone_number.start_with?("+911800", "+91800")
  end

  def formatted_number
    return "-" if phone_number.blank?

    phone_number.sub(/\A\+91/, "0")
  end
end

