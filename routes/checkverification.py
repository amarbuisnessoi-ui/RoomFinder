for row in data:
    output += f"""
    ID: {row['id']}<br>
    Owner ID: {row['owner_id']}<br>
    Status: {row['status']}<br>
    Citizenship: {row['citizenship_number']}<br>
    <hr>
    """