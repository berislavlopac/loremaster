"""Adapters that implement the application's ports: model providers, storage.

The only layer that imports provider SDKs. Their types stop here and never
reach the application or the domain.
"""
