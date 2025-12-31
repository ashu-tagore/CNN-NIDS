"""
PCAP Parser - Basic Implementation

NOTE: For production use, it's recommended to:
1. Use CICFlowMeter to convert PCAP to CSV with all 79 features
2. Then upload the resulting CSV file

This parser provides basic packet-level features but may not match
the exact 79-feature format your model was trained on.
"""

import os

class PCAPParser:
    def __init__(self):
        pass
    
    def parse_pcap(self, filepath):
        """
        Parse PCAP file
        
        For now, this returns an error message suggesting to use CICFlowMeter
        
        Args:
            filepath: path to PCAP file
            
        Returns:
            pandas DataFrame or raises Exception
        """
        raise NotImplementedError(
            "PCAP parsing requires CICFlowMeter for accurate feature extraction.\n\n"
            "Please:\n"
            "1. Use CICFlowMeter to convert your PCAP file to CSV\n"
            "2. Upload the resulting CSV file instead\n\n"
            "CICFlowMeter download: https://www.unb.ca/cic/research/applications.html"
        )
    
    def validate_pcap(self, filepath):
        """Check if file is a valid PCAP file"""
        if not os.path.exists(filepath):
            return False, "File does not exist"
        
        # Check file extension
        ext = os.path.splitext(filepath)[1].lower()
        if ext not in ['.pcap', '.pcapng']:
            return False, "File is not a PCAP file"
        
        # Check file size
        size = os.path.getsize(filepath)
        if size == 0:
            return False, "PCAP file is empty"
        
        return True, "PCAP file validated"
