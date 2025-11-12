class AiPromptsController < ApplicationController
  def new; end

  def create
    content = params.dig(:prompt, :content).to_s
    if content.blank?
      flash[:alert] = "Please type a command."
      return redirect_to new_ai_prompt_path
    end

    result = Ai::CommandRouter.process(content)
    flash[:notice] = result[:message] if result[:message].present?
    if result[:redirect_to].present?
      redirect_to result[:redirect_to]
    elsif result[:campaign_id].present?
      redirect_to campaign_path(result[:campaign_id])
    else
      redirect_to new_ai_prompt_path
    end
  rescue => e
    Rails.logger.error("[AiPromptsController] #{e.message}")
    flash[:alert] = "Sorry, something went wrong."
    redirect_to new_ai_prompt_path
  end
end

