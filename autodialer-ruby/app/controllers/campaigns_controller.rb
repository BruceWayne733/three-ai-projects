class CampaignsController < ApplicationController
  before_action :set_campaign, only: %i[show start generate_script]

  def index
    @campaigns = Campaign.recent.includes(:call_entries)
    @recent_entries = CallEntry.recent.limit(25)
  end

  def new
    @campaign = Campaign.new
  end

  def create
    @campaign = Campaign.new(campaign_params)
    numbers = collect_numbers
    script = params[:campaign][:script].presence || generate_script_from_ai

    @campaign.script = script

    if @campaign.save
      begin
        @campaign.queue_numbers!(numbers:, script:)
        flash[:notice] = "Campaign saved with #{@campaign.total_contacts} contacts."
        redirect_to campaign_path(@campaign)
      rescue ArgumentError => e
        @campaign.destroy
        flash.now[:alert] = e.message
        render :new, status: :unprocessable_entity
      end
    else
      flash.now[:alert] = "Could not create campaign."
      render :new, status: :unprocessable_entity
    end
  end

  def show
    @call_entries = @campaign.call_entries.recent
  end

  def start
    @campaign.start!
    redirect_to campaign_path(@campaign), notice: "Campaign is starting."
  end

  def generate_script
    script = Ai::CallScriptGenerator.generate(topic: params[:topic].presence || @campaign.name)
    render json: { script: script.strip }
  end

  private

  def set_campaign
    @campaign = Campaign.find(params[:id])
  end

  def campaign_params
    params.require(:campaign).permit(:name, :description, :script)
  end

  def collect_numbers
    raw_numbers = []
    raw_numbers += params[:campaign][:number_list].to_s.split(/[\n,;]/)
    raw_numbers += parse_uploaded_file if params[:campaign][:number_file].present?
    raw_numbers
  end

  def parse_uploaded_file
    uploaded = params[:campaign][:number_file]
    return [] unless uploaded.respond_to?(:read)

    content = uploaded.read
    content.to_s.split(/[\n,;]/)
  end

  def generate_script_from_ai
    return if params[:campaign][:generate_script_with_ai] != "1"

    topic = params[:campaign][:description].presence || params[:campaign][:name]
    Ai::CallScriptGenerator.generate(topic: topic)
  end
end

