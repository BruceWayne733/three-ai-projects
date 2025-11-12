class CallEntriesController < ApplicationController
  before_action :set_campaign

  def index
    @call_entries =
      if @campaign.call_entries.respond_to?(:page)
        @campaign.call_entries.recent.page(params[:page]).per(50)
      else
        @campaign.call_entries.recent.limit(200)
      end
  end

  private

  def set_campaign
    @campaign = Campaign.find(params[:campaign_id])
  end
end

