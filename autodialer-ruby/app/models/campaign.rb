class Campaign < ApplicationRecord
  has_many :call_entries, dependent: :destroy

  STATUSES = %w[draft queued running completed failed paused].freeze

  validates :name, presence: true
  validates :status, inclusion: { in: STATUSES }

  scope :recent, -> { order(created_at: :desc) }

  def queue_numbers!(numbers:, script: nil)
    sanitized_numbers = normalize_numbers(numbers)
    ApplicationRecord.transaction do
      call_entries.destroy_all
      raise ArgumentError, "No valid numbers provided" if sanitized_numbers.blank?
      sanitized_numbers.each do |number|
        call_entries.create!(phone_number: number)
      end
      update!(
        total_contacts: sanitized_numbers.size,
        completed_contacts: 0,
        failed_contacts: 0,
        script: script.presence || self.script,
        status: "queued"
      )
    end
  end

  def start!
    update!(status: "running")
    CampaignDialerJob.perform_later(id)
  end

  def mark_completed_if_needed!
    if call_entries.exists?(status: %w[queued dialing])
      # still in progress
      return
    end

    new_status = if call_entries.where(status: "failed").count == total_contacts
                   "failed"
                 else
                   "completed"
                 end
    update!(status: new_status)
  end

  def increment_counters!(entry)
    if entry.status == "completed"
      increment!(:completed_contacts)
    elsif entry.status == "failed"
      increment!(:failed_contacts)
    end
  end

  def progress_percentage
    return 0 if total_contacts.zero?

    ((completed_contacts + failed_contacts).to_f / total_contacts * 100).round
  end

  private

  def normalize_numbers(numbers)
    Array(numbers)
      .map { |raw| raw.to_s.strip }
      .reject(&:blank?)
      .uniq
      .map { |number| normalize_single_number(number) }
      .compact
      .select do |number|
        number.match?(/\A\+911[89]00\d{7}\z/) || number.match?(/\A\+91\d{10}\z/)
      end
      .first(500)
  end

  def normalize_single_number(number)
    digits = number.gsub(/\D/, "")
    return if digits.blank?

    digits = digits.sub(/\A0+/, "")
    digits = digits.sub(/\A91(?=1[89]00\d{7})/, "911800")

    normalized =
      case digits.length
      when 10
        "91#{digits}"
      when 11
        digits.start_with?("1800") ? "91#{digits}" : digits
      when 12
        digits.start_with?("91") ? digits : "91#{digits}"
      when 13
        digits
      else
        digits
      end

    "+#{normalized}"
  rescue
    nil
  end
end

