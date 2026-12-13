# Data handling

The Python examples read supplied values and the included catalog locally. The terminal bots have no external channel. Both MCP servers communicate over standard input and output and expose no network listener. They do not request tenant credentials, persist conversations or contact a model.

An MCP host can still send inputs or results to a model and store history. Review that host's data policy. Use fictional input for testing.

The packaged skills and declarative agents consist of instructions and examples. They declare no remote connectors or actions. When installed, they run in the selected host, which may have access to work data. Microsoft 365 storage, retention, access and sharing policies still apply. Consider retrieval scope and use only approved material.

GitHub hosts the source and downloads. Following external links opens the relevant service. Never post personal data, tenant exports or credentials in an issue.
