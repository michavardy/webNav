# File Manager Agent
- recieves a directory with all usable files
- can read and write files
- Base64 encoding / decode
- zip unzip
- can provide agents with data like keys or numbers


# planner agent
- opens up session
- takes user query
- makes a plan for user query

## Navigation loop
- can provide nagivation agent with directions
- receives updates from navigation agent

# navigation agent
- takes  a navigation plan
- makes a web session
- formulates an initial url
- returns html

## Additional Steps Loop
- does this url satisfy the navigation plan?
- are there additional setps to the plan?
- injects playwrite code ito web session
- gets new html

## External data loop
- can request files, or data from file manager agent


