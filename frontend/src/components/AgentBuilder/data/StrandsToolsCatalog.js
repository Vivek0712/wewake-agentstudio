// Comprehensive Strands Tools Catalog
// This file contains all available Strands tools with their parameters and configuration options

export const STRANDS_TOOLS_CATALOG = {
  // 1. A2A Client
  a2a_client: {
    id: 'a2a_client',
    name: 'A2A Client',
    description: 'Connect to other agents via A2A (Agent-to-Agent) protocol',
    category: 'communication',
    icon: '🤖',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {
        known_agent_urls: {
          type: 'array',
          label: 'Known Agent URLs',
          description: 'List of agent URLs to connect to',
          placeholder: '["http://localhost:9000", "http://agent2:9001"]',
          required: true,
          defaultValue: []
        }
      }
    },
    environment_variables: [],
    systemPromptAddition: 'You can connect to other agents using the A2A client. Use known_agent_urls to specify the URLs of agents you want to connect to.',
    usage: {
      known_agent_urls: 'List of agent URLs to connect to',
      codeExample: 'provider = A2AClientToolProvider(known_agent_urls=["http://localhost:9000"]); agent = Agent(tools=provider.tools)'
    }
  },

  // 2. File Read
  file_read: {
    id: 'file_read',
    name: 'File Read',
    description: 'Read contents of files and directories with advanced search capabilities',
    category: 'file',
    icon: '📖',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'FILE_READ_RECURSIVE_DEFAULT': {
          type: 'boolean',
          default: 'true',
          description: 'Default setting for recursive file searching'
        },
        'FILE_READ_CONTEXT_LINES_DEFAULT': {
          type: 'number',
          default: '2',
          description: 'Default number of context lines around search matches'
        },
        'FILE_READ_START_LINE_DEFAULT': {
          type: 'number',
          default: '0',
          description: 'Default starting line number for lines mode'
        },
        'FILE_READ_CHUNK_OFFSET_DEFAULT': {
          type: 'number',
          default: '0',
          description: 'Default byte offset for chunk mode'
        },
        'FILE_READ_DIFF_TYPE_DEFAULT': {
          type: 'select',
          options: ['unified', 'context', 'side-by-side'],
          default: 'unified',
          description: 'Default diff type for file comparisons'
        },
        'FILE_READ_USE_GIT_DEFAULT': {
          type: 'boolean',
          default: 'true',
          description: 'Default setting for using git in time machine mode'
        },
        'FILE_READ_NUM_REVISIONS_DEFAULT': {
          type: 'number',
          default: '5',
          description: 'Default number of revisions to show in time machine mode'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'FILE_READ_RECURSIVE_DEFAULT',
      'FILE_READ_CONTEXT_LINES_DEFAULT',
      'FILE_READ_START_LINE_DEFAULT',
      'FILE_READ_CHUNK_OFFSET_DEFAULT',
      'FILE_READ_DIFF_TYPE_DEFAULT',
      'FILE_READ_USE_GIT_DEFAULT',
      'FILE_READ_NUM_REVISIONS_DEFAULT'
    ],
    systemPromptAddition: 'You can read files and search through their contents. Specify the file path and any search criteria. You can also use advanced features like recursive search, context lines, and git history.',
    usage: {
      prompt: 'Optional: Specify specific files you want to work with'
    }
  },

  // 3. File Write
  file_write: {
    id: 'file_write',
    name: 'File Write',
    description: 'Write content to files with various modes',
    category: 'file',
    icon: '✍️',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can write content to files. Specify the file path and content. Be careful when writing files as this can overwrite existing content.',
    usage: {
      prompt: 'Optional: Specify specific files you want to work with'
    }
  },

  // 4. Editor
  editor: {
    id: 'editor',
    name: 'Editor',
    description: 'Edit files with syntax highlighting and advanced features',
    category: 'development',
    icon: '📝',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'EDITOR_DIR_TREE_MAX_DEPTH': {
          type: 'number',
          default: '2',
          description: 'Maximum depth for directory tree visualization'
        },
        'EDITOR_DEFAULT_STYLE': {
          type: 'select',
          options: ['default', 'dark', 'light', 'monokai'],
          default: 'default',
          description: 'Default style for output panels'
        },
        'EDITOR_DEFAULT_LANGUAGE': {
          type: 'select',
          options: ['python', 'javascript', 'java', 'cpp', 'csharp', 'php', 'ruby', 'go', 'rust', 'html', 'css', 'json', 'yaml', 'markdown'],
          default: 'python',
          description: 'Default language for syntax highlighting'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'EDITOR_DIR_TREE_MAX_DEPTH',
      'EDITOR_DEFAULT_STYLE',
      'EDITOR_DEFAULT_LANGUAGE'
    ],
    systemPromptAddition: 'You can edit files with syntax highlighting and advanced features. The editor supports multiple programming languages and themes.',
    usage: {
      prompt: 'Optional: Specify specific files you want to work with'
    }
  },

  // 5. Shell
  shell: {
    id: 'shell',
    name: 'Shell',
    description: 'Execute shell commands with timeout and safety controls',
    category: 'system',
    icon: '💻',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'SHELL_DEFAULT_TIMEOUT': {
          type: 'number',
          default: '900',
          description: 'Default timeout in seconds for shell commands'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'SHELL_DEFAULT_TIMEOUT'
    ],
    systemPromptAddition: 'You can execute shell commands. Be careful with system commands and always consider the security implications. Commands have a default timeout.',
    usage: {
      prompt: 'Optional: Specify specific commands you want to use'
    }
  },

  // 6. HTTP Request
  http_request: {
    id: 'http_request',
    name: 'HTTP Request',
    description: 'Make HTTP requests with authentication and various methods',
    category: 'network',
    icon: '🌐',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'URL': {
          type: 'string',
          default: '',
          description: 'Default URL for requests (optional)'
        }
      },
      configFields: {
        auth_env_var: {
          type: 'string',
          label: 'Auth Environment Variable',
          description: 'Name of environment variable containing the auth token (optional)',
          placeholder: 'API_TOKEN',
          required: false,
          defaultValue: ''
        }
      }
    },
    environment_variables: [
      'URL'
    ],
    systemPromptAddition: 'You can make HTTP requests to APIs and web services. Configure authentication tokens and default URLs as needed.',
    usage: {
      auth_env_var: 'Name of environment variable containing the auth token (optional) - ask from user',
      URL: 'Optional default URL for requests'
    }
  },

  // 7. Tavily Search
  tavily_search: {
    id: 'tavily_search',
    name: 'Tavily Search',
    description: 'Search the web using Tavily AI search engine',
    category: 'knowledge',
    icon: '🔍',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'TAVILY_API_KEY': {
          type: 'string',
          default: '',
          description: 'Tavily API key (required)',
          required: true
        }
      },
      configFields: {}
    },
    environment_variables: [
      'TAVILY_API_KEY'
    ],
    systemPromptAddition: 'You can search the web using Tavily AI search engine. This provides access to real-time information from the internet.',
    usage: {
      TAVILY_API_KEY: 'Tavily API key (required)'
    }
  },

  // 8. Tavily Extract
  tavily_extract: {
    id: 'tavily_extract',
    name: 'Tavily Extract',
    description: 'Extract structured data from web pages using Tavily',
    category: 'knowledge',
    icon: '📊',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'TAVILY_API_KEY': {
          type: 'string',
          default: '',
          description: 'Tavily API key (required)',
          required: true
        }
      },
      configFields: {}
    },
    environment_variables: [
      'TAVILY_API_KEY'
    ],
    systemPromptAddition: 'You can extract structured data from web pages using Tavily. This is useful for getting specific information from websites.',
    usage: {
      TAVILY_API_KEY: 'Tavily API key (required)'
    }
  },

  // 9. Tavily Crawl
  tavily_crawl: {
    id: 'tavily_crawl',
    name: 'Tavily Crawl',
    description: 'Crawl websites and extract content using Tavily',
    category: 'knowledge',
    icon: '🕷️',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'TAVILY_API_KEY': {
          type: 'string',
          default: '',
          description: 'Tavily API key (required)',
          required: true
        }
      },
      configFields: {}
    },
    environment_variables: [
      'TAVILY_API_KEY'
    ],
    systemPromptAddition: 'You can crawl websites and extract their content using Tavily. This is useful for gathering information from multiple pages.',
    usage: {
      TAVILY_API_KEY: 'Tavily API key (required)'
    }
  },

  // 10. Tavily Map
  tavily_map: {
    id: 'tavily_map',
    name: 'Tavily Map',
    description: 'Create knowledge maps from web content using Tavily',
    category: 'knowledge',
    icon: '🗺️',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'TAVILY_API_KEY': {
          type: 'string',
          default: '',
          description: 'Tavily API key (required)',
          required: true
        }
      },
      configFields: {}
    },
    environment_variables: [
      'TAVILY_API_KEY'
    ],
    systemPromptAddition: 'You can create knowledge maps from web content using Tavily. This helps organize and visualize information relationships.',
    usage: {
      TAVILY_API_KEY: 'Tavily API key (required)'
    }
  },

  // 11. Python REPL
  python_repl: {
    id: 'python_repl',
    name: 'Python REPL',
    description: 'Execute Python code in an interactive REPL environment',
    category: 'development',
    icon: '🐍',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'PYTHON_REPL_BINARY_MAX_LEN': {
          type: 'number',
          default: '100',
          description: 'Maximum length for binary content before truncation'
        },
        'PYTHON_REPL_INTERACTIVE': {
          type: 'boolean',
          default: 'false',
          description: 'Enable interactive PTY mode'
        },
        'PYTHON_REPL_RESET_STATE': {
          type: 'boolean',
          default: 'false',
          description: 'Reset REPL state before execution'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'PYTHON_REPL_BINARY_MAX_LEN',
      'PYTHON_REPL_INTERACTIVE',
      'PYTHON_REPL_RESET_STATE'
    ],
    systemPromptAddition: 'You can execute Python code in an interactive REPL environment. This allows you to run Python scripts and interact with the results.',
    usage: {
      prompt: 'Optional: Specify specific Python commands or scripts you want to use'
    }
  },

  // 12. Calculator
  calculator: {
    id: 'calculator',
    name: 'Calculator',
    description: 'Advanced mathematical calculations with scientific functions',
    category: 'utility',
    icon: '🧮',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'CALCULATOR_MODE': {
          type: 'select',
          options: ['evaluate', 'simplify', 'expand', 'factor', 'solve'],
          default: 'evaluate',
          description: 'Default calculation mode'
        },
        'CALCULATOR_PRECISION': {
          type: 'number',
          default: '10',
          description: 'Number of decimal places'
        },
        'CALCULATOR_SCIENTIFIC': {
          type: 'boolean',
          default: 'false',
          description: 'Use scientific notation'
        },
        'CALCULATOR_FORCE_NUMERIC': {
          type: 'boolean',
          default: 'false',
          description: 'Force numeric evaluation'
        },
        'CALCULATOR_FORCE_SCIENTIFIC_THRESHOLD': {
          type: 'number',
          default: '1000000000000000000000',
          description: 'Threshold for auto scientific notation'
        },
        'CALCULATOR_DERIVE_ORDER': {
          type: 'number',
          default: '1',
          description: 'Default derivative order'
        },
        'CALCULATOR_SERIES_POINT': {
          type: 'number',
          default: '0',
          description: 'Default series expansion point'
        },
        'CALCULATOR_SERIES_ORDER': {
          type: 'number',
          default: '5',
          description: 'Default series expansion order'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'CALCULATOR_MODE',
      'CALCULATOR_PRECISION',
      'CALCULATOR_SCIENTIFIC',
      'CALCULATOR_FORCE_NUMERIC',
      'CALCULATOR_FORCE_SCIENTIFIC_THRESHOLD',
      'CALCULATOR_DERIVE_ORDER',
      'CALCULATOR_SERIES_POINT',
      'CALCULATOR_SERIES_ORDER'
    ],
    systemPromptAddition: 'You can perform advanced mathematical calculations including scientific functions, derivatives, series expansions, and symbolic math.',
    usage: {}
  },

  // 13. Use AWS
  use_aws: {
    id: 'use_aws',
    name: 'Use AWS',
    description: 'Interact with AWS services and resources',
    category: 'cloud',
    icon: '☁️',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can interact with AWS services. Ensure AWS environment variables (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION) are properly configured.',
    usage: {
      warning: 'Ensure the AWS environment variables are set. Just give warning.'
    }
  },

  // 14. Nova Reels
  nova_reels: {
    id: 'nova_reels',
    name: 'Nova Reels',
    description: 'Generate video content using Nova AI',
    category: 'media',
    icon: '🎬',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'NOVA_REEL_DEFAULT_SEED': {
          type: 'number',
          default: '0',
          description: 'Default seed for video generation'
        },
        'NOVA_REEL_DEFAULT_FPS': {
          type: 'number',
          default: '24',
          description: 'Frames per second'
        },
        'NOVA_REEL_DEFAULT_DIMENSION': {
          type: 'select',
          options: ['1280x720', '1920x1080', '854x480', '640x360'],
          default: '1280x720',
          description: 'Resolution'
        },
        'NOVA_REEL_DEFAULT_MAX_RESULTS': {
          type: 'number',
          default: '10',
          description: 'Max number of jobs'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'NOVA_REEL_DEFAULT_SEED',
      'NOVA_REEL_DEFAULT_FPS',
      'NOVA_REEL_DEFAULT_DIMENSION',
      'NOVA_REEL_DEFAULT_MAX_RESULTS'
    ],
    systemPromptAddition: 'You can generate video content using Nova AI. Configure default settings for seed, FPS, resolution, and maximum results.',
    usage: {}
  },

  // 15. Generate Image Stability
  generate_image_stability: {
    id: 'generate_image_stability',
    name: 'Generate Image (Stability)',
    description: 'Generate images using Stability AI',
    category: 'media',
    icon: '🎨',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can generate images using Stability AI. Provide detailed prompts for best results.',
    usage: {}
  },

  // 16. Generate Image
  generate_image: {
    id: 'generate_image',
    name: 'Generate Image',
    description: 'Generate images using OpenAI DALL-E',
    category: 'media',
    icon: '🖼️',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can generate images using OpenAI DALL-E. Provide detailed prompts for best results.',
    usage: {}
  },

  // 17. Image Reader
  image_reader: {
    id: 'image_reader',
    name: 'Image Reader',
    description: 'Extract text and analyze content from images',
    category: 'media',
    icon: '👁️',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can extract text and analyze content from images. This is useful for reading text from screenshots, documents, or other visual content.',
    usage: {}
  },

  // 18. Journal
  journal: {
    id: 'journal',
    name: 'Journal',
    description: 'Create and manage journal entries',
    category: 'utility',
    icon: '📔',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can create and manage journal entries. This is useful for keeping track of thoughts, ideas, and progress.',
    usage: {}
  },

  // 19. Think
  think: {
    id: 'think',
    name: 'Think',
    description: 'Internal reasoning and thought process tool',
    category: 'utility',
    icon: '🤔',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can use this tool for internal reasoning and thought processes. This helps organize your thinking before taking actions.',
    usage: {}
  },

  // 20. Load Tool
  load_tool: {
    id: 'load_tool',
    name: 'Load Tool',
    description: 'Dynamically load and use external tools',
    category: 'utility',
    icon: '🔧',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can dynamically load and use external tools. This allows you to extend your capabilities with custom tools.',
    usage: {}
  },

  // 21. Current Time
  current_time: {
    id: 'current_time',
    name: 'Current Time',
    description: 'Get current time and date information',
    category: 'utility',
    icon: '🕐',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'DEFAULT_TIMEZONE': {
          type: 'select',
          options: ['UTC', 'America/New_York', 'America/Los_Angeles', 'Europe/London', 'Asia/Tokyo', 'Australia/Sydney'],
          default: 'UTC',
          description: 'Default timezone'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'DEFAULT_TIMEZONE'
    ],
    systemPromptAddition: 'You can get current time and date information. Configure the default timezone for consistent time reporting.',
    usage: {}
  },

  // 22. Sleep
  sleep: {
    id: 'sleep',
    name: 'Sleep',
    description: 'Pause execution for a specified duration',
    category: 'utility',
    icon: '😴',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'MAX_SLEEP_SECONDS': {
          type: 'number',
          default: '300',
          description: 'Maximum allowed sleep duration in seconds'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'MAX_SLEEP_SECONDS'
    ],
    systemPromptAddition: 'You can pause execution for a specified duration. This is useful for waiting between operations or implementing delays.',
    usage: {}
  },

  // 23. Cron
  cron: {
    id: 'cron',
    name: 'Cron',
    description: 'Schedule and manage cron jobs',
    category: 'automation',
    icon: '⏰',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can schedule and manage recurring tasks using cron expressions. This is useful for automation and periodic operations.',
    usage: {}
  },

  // 24. Slack
  slack: {
    id: 'slack',
    name: 'Slack',
    description: 'Interact with Slack workspace and channels',
    category: 'communication',
    icon: '💬',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'SLACK_BOT_TOKEN': {
          type: 'string',
          default: '',
          description: 'xoxb-... token from Slack app',
          required: true
        },
        'SLACK_APP_TOKEN': {
          type: 'string',
          default: '',
          description: 'xapp-... token with Socket Mode enabled',
          required: true
        },
        'STRANDS_SLACK_LISTEN_ONLY_TAG': {
          type: 'string',
          default: '',
          description: 'Only process messages with this tag (optional)'
        },
        'STRANDS_SLACK_AUTO_REPLY': {
          type: 'boolean',
          default: 'false',
          description: 'Enable auto replies'
        },
        'SLACK_DEFAULT_EVENT_COUNT': {
          type: 'number',
          default: '42',
          description: 'Default events to retrieve'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'SLACK_BOT_TOKEN',
      'SLACK_APP_TOKEN',
      'STRANDS_SLACK_LISTEN_ONLY_TAG',
      'STRANDS_SLACK_AUTO_REPLY',
      'SLACK_DEFAULT_EVENT_COUNT'
    ],
    systemPromptAddition: 'You can interact with Slack workspace and channels. Configure bot tokens, app tokens, and auto-reply settings.',
    usage: {
      SLACK_BOT_TOKEN: 'xoxb-... token from Slack app',
      SLACK_APP_TOKEN: 'xapp-... token with Socket Mode enabled',
      STRANDS_SLACK_LISTEN_ONLY_TAG: 'Only process messages with this tag (optional)',
      STRANDS_SLACK_AUTO_REPLY: 'Set to "true" to enable automatic replies'
    }
  },

  // 25. Speak
  speak: {
    id: 'speak',
    name: 'Speak',
    description: 'Convert text to speech using various voices and styles',
    category: 'media',
    icon: '🗣️',
    requiresConfig: true,
    async: false,
    enhancedConfig: {
      environmentVariables: {
        'SPEAK_DEFAULT_STYLE': {
          type: 'select',
          options: ['green', 'blue', 'red', 'yellow', 'purple'],
          default: 'green',
          description: 'Default style'
        },
        'SPEAK_DEFAULT_MODE': {
          type: 'select',
          options: ['fast', 'high'],
          default: 'fast',
          description: 'Default speech mode (fast) / high for Amazon Polly'
        },
        'SPEAK_DEFAULT_VOICE_ID': {
          type: 'string',
          default: 'Joanna',
          description: 'Default Polly voice ID'
        },
        'SPEAK_DEFAULT_OUTPUT_PATH': {
          type: 'string',
          default: 'speech_output.mp3',
          description: 'Default audio path'
        },
        'SPEAK_DEFAULT_PLAY_AUDIO': {
          type: 'boolean',
          default: 'true',
          description: 'Play audio by default'
        }
      },
      configFields: {}
    },
    environment_variables: [
      'SPEAK_DEFAULT_STYLE',
      'SPEAK_DEFAULT_MODE',
      'SPEAK_DEFAULT_VOICE_ID',
      'SPEAK_DEFAULT_OUTPUT_PATH',
      'SPEAK_DEFAULT_PLAY_AUDIO'
    ],
    systemPromptAddition: 'You can convert text to speech using various voices and styles. Configure default settings for style, mode, voice, and output.',
    usage: {}
  },

  // 26. Stop
  stop: {
    id: 'stop',
    name: 'Stop',
    description: 'Stop current execution and return control',
    category: 'utility',
    icon: '⏹️',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can stop current execution and return control. This is useful for interrupting long-running operations.',
    usage: {}
  },

  // 27. Handoff to User
  handoff_to_user: {
    id: 'handoff_to_user',
    name: 'Handoff to User',
    description: 'Transfer control to the user for manual intervention',
    category: 'utility',
    icon: '👤',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can transfer control to the user for manual intervention. This is useful when you need human input or decision-making.',
    usage: {}
  },

  // 28. Batch
  batch: {
    id: 'batch',
    name: 'Batch',
    description: 'Execute multiple operations in batch mode',
    category: 'utility',
    icon: '📦',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can execute multiple operations in batch mode. This is useful for processing large amounts of data or performing repetitive tasks.',
    usage: {}
  },

  // 29. Use Computer
  use_computer: {
    id: 'use_computer',
    name: 'Use Computer',
    description: 'Interact with computer system and applications',
    category: 'system',
    icon: '💻',
    requiresConfig: false,
    async: false,
    enhancedConfig: {
      environmentVariables: {},
      configFields: {}
    },
    environment_variables: [],
    systemPromptAddition: 'You can interact with the computer system and applications. This allows you to control various aspects of the computer.',
    usage: {}
  }
};

// Tool categories for organization
export const TOOL_CATEGORIES = {
  development: {
    name: 'Development',
    icon: '💻',
    description: 'Code editing, Python execution, and development tools'
  },
  file: {
    name: 'File Operations',
    icon: '📁',
    description: 'Read, write, and manage files'
  },
  system: {
    name: 'System',
    icon: '⚙️',
    description: 'Environment variables, shell commands, and system operations'
  },
  automation: {
    name: 'Automation',
    icon: '🤖',
    description: 'Cron jobs and automated tasks'
  },
  network: {
    name: 'Network',
    icon: '🌐',
    description: 'HTTP requests and API interactions'
  },
  communication: {
    name: 'Communication',
    icon: '💬',
    description: 'Slack and messaging tools'
  },
  media: {
    name: 'Media',
    icon: '🎭',
    description: 'Image generation, video creation, and text-to-speech'
  },
  cloud: {
    name: 'Cloud',
    icon: '☁️',
    description: 'AWS services and cloud operations'
  },
  knowledge: {
    name: 'Knowledge',
    icon: '🧠',
    description: 'Knowledge base retrieval and information search'
  },
  utility: {
    name: 'Utilities',
    icon: '🔧',
    description: 'Calculator, time, and general utilities'
  }
};

// Get tools by category
export const getToolsByCategory = () => {
  const categorized = {};
  
  Object.values(STRANDS_TOOLS_CATALOG).forEach(tool => {
    if (!categorized[tool.category]) {
      categorized[tool.category] = [];
    }
    categorized[tool.category].push(tool);
  });
  
  return categorized;
};

// Get all tools as a flat array
export const getAllTools = () => {
  return Object.values(STRANDS_TOOLS_CATALOG);
};

// Get tool by ID
export const getToolById = (id) => {
  return STRANDS_TOOLS_CATALOG[id];
}; 