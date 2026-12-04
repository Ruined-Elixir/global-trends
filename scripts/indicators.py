INDICATORS = {
    "gdp_pc_const": dict(code="NY.GDP.PCAP.KD",
        label="GDP per capita (constant 2015 US$)",
        prefix="$", div=1, decimals=0, scale="log"),
    "population": dict(code="SP.POP.TOTL",
        label="Population (millions)",
        prefix="", div=1e6, decimals=1, scale="linear"),
    "fertility": dict(code="SP.DYN.TFRT.IN",
        label="Births per woman",
        prefix="", div=1, decimals=2, scale="linear"),
    "life_expectancy": dict(code="SP.DYN.LE00.IN",
        label="Life expectancy at birth (years)",
        prefix="", div=1, decimals=1, scale="linear"),
}