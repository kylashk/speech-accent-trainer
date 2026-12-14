module Scorer
  class Error < StandardError; end

  # The scorer answered with an HTTP error, such as 422 for audio too short to align.
  class Rejected < Error
    attr_reader :status

    def initialize(status, body)
      @status = status
      super("Scorer answered #{status}: #{body.to_s.truncate(200)}")
    end
  end

  # Under the Fly edge's patience, so a slow scorer becomes "unavailable" rather than a 502.
  TIMEOUT = 15
  NETWORK_ERRORS = [ SystemCallError, IOError, SocketError, Timeout::Error, OpenSSL::SSL::SSLError ].freeze

  def self.score(blob, sentence_id)
    uri = URI("#{ENV.fetch("SCORER_URL", "http://localhost:8000")}/score")
    request = Net::HTTP::Post.new(uri)
    request["X-Scorer-Token"] = ENV["SCORER_TOKEN"] if ENV["SCORER_TOKEN"].present?
    audio = [ "audio", blob.download, { filename: blob.filename.to_s, content_type: blob.content_type } ]
    request.set_form([ audio, [ "sentence_id", sentence_id ] ], "multipart/form-data")

    response = Net::HTTP.start(uri.host, uri.port, use_ssl: uri.scheme == "https",
                               open_timeout: TIMEOUT, read_timeout: TIMEOUT, write_timeout: TIMEOUT) do |http|
      http.request(request)
    end
    raise Rejected.new(response.code.to_i, response.body) unless response.is_a?(Net::HTTPSuccess)

    JSON.parse(response.body)
  rescue *NETWORK_ERRORS, JSON::ParserError => error
    raise Error, "Scorer failed: #{error.class}: #{error.message}"
  end
end
