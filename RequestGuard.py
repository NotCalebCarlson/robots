import requests


class RequestGurad:
    """ A gatekeeper class for web requests
    """

    def __init__(self, url):
        """ A gatekeeper class for web requests
        Args:
            url: The url of the website assigned to this gatekeeper
        """
        self.url = url
        self.