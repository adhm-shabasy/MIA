"""
ENCODING: checksum is computed by taking each character, turning it to
ASCII code, multiplying it by the fibonacci number corresponding to its
index + 1 (as to escape from multiplying the first character by zero 
and neglecting its weight) and then applying mod 181 (a three digit 
prime number) before summing all that up as the checksum, which will
always be represented as a three didgit number (ex. 018) 
"""

def fibonacci(n):
    a, b = 0, 1
    for i in range(n):
        a, b = b, a+b
    return b

def compute_checksum(ticket_id):
    sum = 0
    for i, char in enumerate(ticket_id):
        sum = (sum + ord(char) * fibonacci(i+1)) % 181
    return sum

class TicketCodec:
    def encode(self, ticket_id):
        checksum = compute_checksum(ticket_id)
        return f"{ticket_id}-{checksum:03d}"
    
    def decode(self, barcode):
        if "-" not in barcode:
            return "CORRUPTED TICKET"
        
        ticket_id, extension = barcode.rsplit("-", 1)

        if not extension.isdigit():
            return "CORRUPTED TICKET"
        
        checksum = int(extension)
        expected = compute_checksum(ticket_id)

        if checksum == expected:
            return ticket_id
        else:
            return "CORRUPTED TICKET"
        
def main():
    codec = TicketCodec()
 
    sample_ids = ["MIA2026GATE7", "VIP001SEAT12", "STAFF-ACCESS-9"]
 
    barcodes = []
    print("=== Encoding sample tickets ===")
    for ticket_id in sample_ids:
        barcode = codec.encode(ticket_id)
        barcodes.append(barcode)
        print(f"encode({ticket_id}) -> {barcode}")
 
    print("\n=== Decoding barcodes ===")
    for barcode in barcodes:
        result = codec.decode(barcode)
        print(f"decode({barcode}) -> {result}")
 
    print("\n=== Corrupting one character ===")
    for barcode in barcodes:
        corrupted = "X" + barcode[1:]
        result = codec.decode(corrupted)
        print(f"decode({corrupted}) -> {result}")
 
 
if __name__ == "__main__":
    main()